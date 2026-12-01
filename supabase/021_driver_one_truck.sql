-- 1 Dec 2026 (his rule): a driver is on one truck at a time. When he is given a vehicle,
-- he is taken off every other vehicle he is on (cars excluded), last day = the day before the new start.
-- 1 Dec 2026 (his rule): an Admin may leave the start date empty when it is not known.
CREATE OR REPLACE FUNCTION public.change_driver(p_vehicle bigint, p_new bigint, p_start date, p_end date, p_note text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare v vehicles%rowtype; w vehicles%rowtype; oldname text; newname text; em text; moved text[] := '{}';
begin
 if not app.can_edit() then raise exception 'You are not allowed to change drivers'; end if;
 select * into v from vehicles where id=p_vehicle for update;
 if not found then raise exception 'Vehicle not found'; end if;
 if p_new is null and v.driver_id is null then raise exception 'There is no driver on this vehicle now'; end if;
 if p_new = v.driver_id then raise exception 'That driver is already on this vehicle'; end if;
 if p_start is null and not app.is_admin() then raise exception 'Choose the start date'; end if;
 if p_end is not null and p_end >= p_start then raise exception 'The old driver last day must be before the start date'; end if;
 if v.driver_since is not null and p_end is not null and p_end < v.driver_since then raise exception 'The old driver last day is before he started'; end if;
 select passport_name into oldname from people where id=v.driver_id;
 if p_new is not null then
   select passport_name into newname from people where id=p_new;
   if newname is null then raise exception 'Driver not found'; end if;
 end if;
 select email into em from app_users where id=auth.uid();
 if v.driver_id is not null then
   insert into board_history(vehicle_id,driver_id,from_date,to_date,note)
   values(v.id,v.driver_id,v.driver_since,p_end,nullif(trim(coalesce(p_note,'')),''));
 end if;
 update vehicles set driver_id=p_new, driver_since=case when p_new is null then null else p_start end where id=v.id;
 insert into change_log(by_user,by_email,kind,vehicle_id,summary,details)
 values(auth.uid(),em,'driver',v.id,case when p_new is null then format('%s: driver changed from %s to no driver (none from us) (from %s)',v.number,coalesce(oldname,'nobody'),coalesce(p_start::text,'date not known'))
   else format('%s: driver changed from %s to %s (starts %s)',v.number,coalesce(oldname,'nobody'),newname,coalesce(p_start::text,'date not known')) end,
  jsonb_build_object('old_driver_id',v.driver_id,'old_since',v.driver_since,'old_last_day',p_end,'new_driver_id',p_new,'start',p_start,'note',p_note));
 -- one truck at a time: take him off the other vehicles he is on (not cars)
 if p_new is not null then
   for w in select * from vehicles where driver_id=p_new and id<>v.id and coalesce(class,'')<>'Car / Light Vehicle' for update loop
     insert into board_history(vehicle_id,driver_id,from_date,to_date,note)
     values(w.id,p_new,w.driver_since,p_start - 1,format('moved to %s',v.number));
     update vehicles set driver_id=null, driver_since=null where id=w.id;
     insert into change_log(by_user,by_email,kind,vehicle_id,summary,details)
     values(auth.uid(),em,'driver',w.id,format('%s: driver changed from %s to no driver (from %s) - he moved to %s',w.number,newname,coalesce(p_start::text,'date not known'),v.number),
       jsonb_build_object('old_driver_id',p_new,'old_since',w.driver_since,'old_last_day',p_start - 1,'new_driver_id',null,'start',p_start,'note',format('moved to %s',v.number)));
     moved := moved || w.number;
   end loop;
 end if;
 return jsonb_build_object('ok',true,'old',oldname,'new',newname,'moved_from',to_jsonb(moved));
end $function$;
