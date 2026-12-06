-- Daily locations (7 Dec 2026). TEST VERSION: every record carries env 'test' or 'live'.
-- The test page always sends 'test'. 'live' is refused until a setting row 'live_enabled' exists.
-- Trucks (3XL Truck, Six Wheel): Admin only. Others (Equipment, Other Vehicle, Car): Admin, or role 'loc_editor' (not given to anyone yet).
-- A saved (locked) day can be changed only by an Admin, with a note; the change goes to loc_log.

create table if not exists public.loc_options(
  id bigint generated always as identity primary key,
  kind text not null check (kind in ('place','status','activity','setting')),
  name text not null, color text, sort int not null default 0, active boolean not null default true,
  unique(kind, name));

create table if not exists public.loc_days(
  id bigint generated always as identity primary key,
  env text not null check (env in ('test','live')),
  day date not null,
  vehicle_id bigint not null references public.vehicles(id),
  status text not null, place text, activity text, driver_name text,
  locked boolean not null default false,
  saved_by uuid, saved_at timestamptz not null default now(),
  unique(env, day, vehicle_id));

create table if not exists public.loc_log(
  id bigint generated always as identity primary key,
  at timestamptz not null default now(), by_user uuid, by_email text,
  env text not null, day date not null, vehicle_id bigint not null,
  old jsonb, new jsonb, note text);

alter table public.loc_options enable row level security;
alter table public.loc_days enable row level security;
alter table public.loc_log enable row level security;
create policy loc_options_read on public.loc_options for select to authenticated using (true);
create policy loc_days_read on public.loc_days for select to authenticated using (true);
create policy loc_log_read on public.loc_log for select to authenticated using (app.is_admin());
revoke all on public.loc_options, public.loc_days, public.loc_log from anon;
grant select on public.loc_options, public.loc_days, public.loc_log to authenticated;

create or replace function app.loc_scope(p_class text) returns text language sql immutable as $$
  select case when p_class in ('3XL Truck','Six Wheel') then 'trucks'
              when p_class in ('Equipment','Other Vehicle','Car / Light Vehicle') then 'others'
              else null end $$;

create or replace function app.can_edit_loc(p_class text) returns boolean language sql stable security definer set search_path to 'public' as $$
  select app.is_admin()
      or (app.loc_scope(p_class) = 'others' and exists(select 1 from app_users where id = auth.uid() and role = 'loc_editor')) $$;

create or replace function public.loc_save(p_env text, p_day date, p_rows jsonb, p_note text) returns jsonb
language plpgsql security definer set search_path to 'public' as $f$
declare r jsonb; v vehicles%rowtype; ex loc_days%rowtype; em text; dn text; n_new int := 0; n_upd int := 0; n_lock int := 0;
        st text; pl text; ac text; note text := nullif(trim(coalesce(p_note,'')),'');
begin
 if p_env not in ('test','live') then raise exception 'Unknown environment'; end if;
 if p_env = 'live' and not exists(select 1 from loc_options where kind='setting' and name='live_enabled') then raise exception 'Daily locations are in test only'; end if;
 if p_day is null then raise exception 'Choose the day'; end if;
 if p_day > (now() at time zone 'Asia/Dubai')::date then raise exception 'You cannot save a day that has not come yet'; end if;
 select email into em from app_users where id = auth.uid();
 for r in select * from jsonb_array_elements(coalesce(p_rows,'[]'::jsonb)) loop
   select * into v from vehicles where id = (r->>'vehicle_id')::bigint;
   if not found then raise exception 'Vehicle not found'; end if;
   if not app.can_edit_loc(v.class) then raise exception 'You are not allowed to enter locations for %', v.number; end if;
   st := nullif(trim(coalesce(r->>'status','')),''); pl := nullif(trim(coalesce(r->>'place','')),''); ac := nullif(trim(coalesce(r->>'activity','')),'');
   if st is null or not exists(select 1 from loc_options where kind='status' and name=st and active) then raise exception 'Choose a status for %', v.number; end if;
   if pl is not null and not exists(select 1 from loc_options where kind='place' and name=pl and active) then raise exception 'Choose a place from the list for %', v.number; end if;
   if ac is not null and length(ac) > 120 then raise exception 'The activity is too long for %', v.number; end if;
   select passport_name into dn from people where id = v.driver_id;
   select * into ex from loc_days where env=p_env and day=p_day and vehicle_id=v.id for update;
   if found then
     if ex.status is not distinct from st and ex.place is not distinct from pl and ex.activity is not distinct from ac then continue; end if;
     if ex.locked then
       if not app.is_admin() then raise exception '% on % is saved and locked', v.number, p_day; end if;
       if note is null then raise exception 'Write a note: why are you changing a saved day?'; end if;
       insert into loc_log(by_user,by_email,env,day,vehicle_id,old,new,note)
       values(auth.uid(),em,p_env,p_day,v.id,jsonb_build_object('status',ex.status,'place',ex.place,'activity',ex.activity),jsonb_build_object('status',st,'place',pl,'activity',ac),note);
     end if;
     update loc_days set status=st, place=pl, activity=ac, driver_name=dn, saved_by=auth.uid(), saved_at=now() where id=ex.id;
     n_upd := n_upd + 1;
   else
     insert into loc_days(env,day,vehicle_id,status,place,activity,driver_name,saved_by) values(p_env,p_day,v.id,st,pl,ac,dn,auth.uid());
     n_new := n_new + 1;
   end if;
 end loop;
 return jsonb_build_object('ok',true,'added',n_new,'changed',n_upd);
end $f$;

create or replace function public.loc_lock(p_env text, p_day date, p_scope text) returns jsonb
language plpgsql security definer set search_path to 'public' as $f$
declare n int;
begin
 if p_env not in ('test','live') then raise exception 'Unknown environment'; end if;
 if p_env = 'live' and not exists(select 1 from loc_options where kind='setting' and name='live_enabled') then raise exception 'Daily locations are in test only'; end if;
 if p_scope not in ('trucks','others') then raise exception 'Unknown group'; end if;
 if not (app.is_admin() or (p_scope='others' and exists(select 1 from app_users where id=auth.uid() and role='loc_editor'))) then raise exception 'You are not allowed to save this day'; end if;
 update loc_days d set locked = true from vehicles v
  where d.env=p_env and d.day=p_day and d.vehicle_id=v.id and app.loc_scope(v.class)=p_scope and not d.locked;
 get diagnostics n = row_count;
 return jsonb_build_object('ok',true,'locked',n);
end $f$;

create or replace function public.loc_add_option(p_kind text, p_name text, p_color text) returns jsonb
language plpgsql security definer set search_path to 'public' as $f$
declare nm text := trim(coalesce(p_name,'')); r loc_options%rowtype;
begin
 if not app.is_admin() then raise exception 'Only an Admin can add to the lists'; end if;
 if p_kind not in ('place','status','activity') then raise exception 'Unknown list'; end if;
 if nm = '' then raise exception 'Type the name'; end if;
 if exists(select 1 from loc_options where kind=p_kind and lower(name)=lower(nm)) then raise exception 'That one is already in the list'; end if;
 insert into loc_options(kind,name,color,sort) values(p_kind,nm,nullif(trim(coalesce(p_color,'')),''),(select coalesce(max(sort),0)+1 from loc_options where kind=p_kind)) returning * into r;
 return jsonb_build_object('ok',true,'id',r.id,'name',r.name);
end $f$;

create or replace function public.loc_test_clear() returns jsonb
language plpgsql security definer set search_path to 'public' as $f$
declare a int; b int;
begin
 if not app.is_admin() then raise exception 'Only an Admin can clear the test days'; end if;
 delete from loc_days where env='test'; get diagnostics a = row_count;
 delete from loc_log where env='test'; get diagnostics b = row_count;
 return jsonb_build_object('ok',true,'days',a,'log',b);
end $f$;

revoke all on function public.loc_save(text,date,jsonb,text), public.loc_lock(text,date,text), public.loc_add_option(text,text,text), public.loc_test_clear() from public, anon;
grant execute on function public.loc_save(text,date,jsonb,text), public.loc_lock(text,date,text), public.loc_add_option(text,text,text), public.loc_test_clear() to authenticated;

insert into loc_options(kind,name,color,sort) values
 ('place','Thuban & Masafi','#7F77DD',1),('place','DIC Yard','#5DCAA5',2),('place','Oasis Emaar','#EF9F27',3),('place','AMIA','#85B7EB',4),
 ('place','Abu Dhabi','#D4537E',5),('place','Ras Al Khor','#97C459',6),('place','Fala Yard Jabel Ali','#D85A30',7),('place','Sajaa Garage','#F09595',8),('place','Fala Road','#B4B2A9',9),
 ('status','Active',null,1),('status','Maintenance',null,2),('status','Service',null,3),('status','Day OFF',null,4),('status','Rented Out',null,5),
 ('activity','Crushers To Customers and DIC',null,1),('activity','UAF Excavation',null,2),('activity','DIC Yard to Customers',null,3),('activity','DIC to Customer',null,4),
 ('activity','DIC Yard to Customers / Expo',null,5),('activity','Internal Shifting',null,6),('activity','Fencening Works',null,7),('activity','Break Fixed',null,8),
 ('activity','Tyre Replacement',null,9),('activity','Accident 29th Nov',null,10)
on conflict do nothing;
