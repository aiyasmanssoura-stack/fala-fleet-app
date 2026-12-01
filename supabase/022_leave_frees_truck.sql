-- 1 Dec 2026 (his rules): leave and drivers connected.
-- * putting a driver On Leave / Left takes him off his trucks (cars excluded); the truck is vacant from the leave date.
-- * a vehicle with no driver keeps the date it became vacant in driver_since.
-- * change_driver: one truck per driver (from 021) and an Admin may leave the start date empty.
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
 if v.driver_id is not null and v.driver_since is not null and p_end is not null and p_end < v.driver_since then raise exception 'The old driver last day is before he started'; end if;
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
 update vehicles set driver_id=p_new, driver_since=p_start where id=v.id;   -- with no driver this is the date the truck became vacant
 insert into change_log(by_user,by_email,kind,vehicle_id,summary,details)
 values(auth.uid(),em,'driver',v.id,case when p_new is null then format('%s: driver changed from %s to no driver (none from us) (from %s)',v.number,coalesce(oldname,'nobody'),coalesce(p_start::text,'date not known'))
   else format('%s: driver changed from %s to %s (starts %s)',v.number,coalesce(oldname,'nobody'),newname,coalesce(p_start::text,'date not known')) end,
  jsonb_build_object('old_driver_id',v.driver_id,'old_since',v.driver_since,'old_last_day',p_end,'new_driver_id',p_new,'start',p_start,'note',p_note));
 -- one truck at a time: take him off the other vehicles he is on (not cars)
 if p_new is not null then
   for w in select * from vehicles where driver_id=p_new and id<>v.id and coalesce(class,'')<>'Car / Light Vehicle' for update loop
     insert into board_history(vehicle_id,driver_id,from_date,to_date,note)
     values(w.id,p_new,w.driver_since,p_start - 1,format('moved to %s',v.number));
     update vehicles set driver_id=null, driver_since=p_start where id=w.id;
     insert into change_log(by_user,by_email,kind,vehicle_id,summary,details)
     values(auth.uid(),em,'driver',w.id,format('%s: driver changed from %s to no driver (from %s) - he moved to %s',w.number,newname,coalesce(p_start::text,'date not known'),v.number),
       jsonb_build_object('old_driver_id',p_new,'old_since',w.driver_since,'old_last_day',p_start - 1,'new_driver_id',null,'start',p_start,'note',format('moved to %s',v.number)));
     moved := moved || w.number;
   end loop;
 end if;
 return jsonb_build_object('ok',true,'old',oldname,'new',newname,'moved_from',to_jsonb(moved));
end $function$;


CREATE OR REPLACE FUNCTION public.edit_person_details(p_person bigint, p_status text, p_left date, p_leave_from date, p_leave_to date, p_leave_note text, p_role text, p_emp text, p_note text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare o people%rowtype; em text; n_role text; n_emp text; n_note text; n_lnote text; w vehicles%rowtype; vac date; freed text[] := '{}';
begin
 if not app.is_admin() then raise exception 'Only the administrator can edit driver details'; end if;
 select * into o from people where id=p_person for update;
 if not found then raise exception 'Person not found'; end if;
 if p_status not in ('Active','On Leave','Left') then raise exception 'Choose a status'; end if;
 if p_status='Left' and p_left is null then raise exception 'Enter the last working day'; end if;
 if p_status='On Leave' and p_leave_from is null then raise exception 'Enter when the leave started'; end if;
 n_role := nullif(trim(coalesce(p_role,'')),''); if n_role is null then raise exception 'Role cannot be empty'; end if;
 n_emp := nullif(trim(coalesce(p_emp,'')),''); n_note := nullif(trim(coalesce(p_note,'')),''); n_lnote := nullif(trim(coalesce(p_leave_note,'')),'');
 update people set status=p_status, role=n_role, employee_no=n_emp, note=n_note,
   left_date = case when p_status='Left' then p_left else null end,
   leave_from = case when p_status='On Leave' then p_leave_from else leave_from end,
   leave_to = case when p_status='On Leave' then p_leave_to else leave_to end,
   leave_note = case when p_status='On Leave' then n_lnote else leave_note end,
   updated_at=now(), updated_by=auth.uid() where id=p_person;
 select email into em from app_users where id=auth.uid();
 insert into change_log(by_user,by_email,kind,summary,details) values(auth.uid(),em,'person',
   format('%s: details edited (status %s -> %s)',o.passport_name,o.status,p_status),
   jsonb_build_object('person_id',p_person,'old',jsonb_build_object('status',o.status,'left_date',o.left_date,'leave_from',o.leave_from,'leave_to',o.leave_to,'leave_note',o.leave_note,'role',o.role,'employee_no',o.employee_no,'note',o.note),
     'new',jsonb_build_object('status',p_status,'left_date',p_left,'leave_from',p_leave_from,'leave_to',p_leave_to,'leave_note',n_lnote,'role',n_role,'employee_no',n_emp,'note',n_note)));
 -- 1 Dec 2026 (his rule): on leave or left = no longer on a truck. The truck is vacant from the leave date
 -- (or the day after the last working day); his time on it ends the day before. Cars are not touched.
 if p_status in ('On Leave','Left') then
   vac := case when p_status='On Leave' then p_leave_from else p_left + 1 end;
   for w in select * from vehicles where driver_id=p_person and coalesce(class,'')<>'Car / Light Vehicle' for update loop
     insert into board_history(vehicle_id,driver_id,from_date,to_date,note)
     values(w.id,p_person,w.driver_since,vac - 1,case when p_status='On Leave' then format('on leave from %s',vac) else 'left the company' end);
     update vehicles set driver_id=null, driver_since=vac where id=w.id;
     insert into change_log(by_user,by_email,kind,vehicle_id,summary,details)
     values(auth.uid(),em,'driver',w.id,format('%s: driver changed from %s to no driver (vacant from %s) - %s',w.number,o.passport_name,vac,case when p_status='On Leave' then 'he is on leave' else 'he left the company' end),
       jsonb_build_object('old_driver_id',p_person,'old_since',w.driver_since,'old_last_day',vac - 1,'new_driver_id',null,'start',vac,'note',lower(p_status)));
     freed := freed || w.number;
   end loop;
 end if;
 return jsonb_build_object('ok',true,'freed',to_jsonb(freed),'vacant_from',vac);
end $function$;
