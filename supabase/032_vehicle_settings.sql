-- 032 Vehicle Settings (Admin only): rare changes made from the Papers page > Main information > Settings.
-- No table changes. Two functions:
--   edit_vehicle_main  : registered to, registration emirate, plate number, engine no., mortgage (each change written to change_log; the plate trigger keeps the old number)
--   set_vehicle_status : own vehicle In fleet <-> Out of fleet, with a note. Does not touch driver, site or coupled trailer. Sold stays with mark_vehicle_sold.
create or replace function public.edit_vehicle_main(p_vehicle bigint, p_owner text, p_emirate text, p_number text, p_engine text, p_mortgage text, p_reason text default null)
returns jsonb language plpgsql security definer set search_path to 'public' as $f$
declare v vehicles%rowtype; em text; chg jsonb := '{}'::jsonb; dg text;
  no_ text := nullif(trim(coalesce(p_owner,'')),''); ne text := nullif(trim(coalesce(p_emirate,'')),'');
  nn text := nullif(trim(coalesce(p_number,'')),''); ng text := nullif(trim(coalesce(p_engine,'')),'');
  nm text := nullif(trim(coalesce(p_mortgage,'')),''); rs text := nullif(trim(coalesce(p_reason,'')),'');
begin
  if not app.is_admin() then raise exception 'Only the administrator can change these details'; end if;
  select * into v from vehicles where id = p_vehicle for update;
  if not found then raise exception 'Vehicle not found'; end if;
  if nn is null then raise exception 'The plate number cannot be empty'; end if;
  if nn is distinct from v.number then
    dg := regexp_replace(nn,'\D','','g');
    if dg <> '' and exists (select 1 from vehicles x where x.id <> v.id and regexp_replace(coalesce(x.number,''),'\D','','g') = dg) then
      raise exception 'Another vehicle already has that number'; end if;
  end if;
  if no_ is distinct from v.owner then chg := chg || jsonb_build_object('registered_to', jsonb_build_array(v.owner, no_)); end if;
  if ne is distinct from v.registration_emirate then chg := chg || jsonb_build_object('emirate', jsonb_build_array(v.registration_emirate, ne)); end if;
  if nn is distinct from v.number then chg := chg || jsonb_build_object('number', jsonb_build_array(v.number, nn)); end if;
  if ng is distinct from v.engine_no then chg := chg || jsonb_build_object('engine_no', jsonb_build_array(v.engine_no, ng)); end if;
  if nm is distinct from v.mortgage then chg := chg || jsonb_build_object('mortgage', jsonb_build_array(v.mortgage, nm)); end if;
  if chg = '{}'::jsonb then raise exception 'Nothing changed'; end if;
  select email into em from app_users where id = auth.uid();
  update vehicles set owner = no_, registration_emirate = ne, number = nn, engine_no = ng, mortgage = nm, updated_at = now(), updated_by = auth.uid() where id = v.id;
  insert into change_log(by_user, by_email, kind, vehicle_id, summary, details)
  values (auth.uid(), em, 'vehicle', v.id, format('%s: main information changed (%s)', nn, (select string_agg(k, ', ') from jsonb_object_keys(chg) k)),
    jsonb_build_object('changes', chg, 'reason', rs));
  return jsonb_build_object('ok', true, 'number', nn);
end $f$;

create or replace function public.set_vehicle_status(p_vehicle bigint, p_status text, p_note text default null)
returns jsonb language plpgsql security definer set search_path to 'public' as $f$
declare v vehicles%rowtype; em text; nt text := nullif(trim(coalesce(p_note,'')),'');
begin
  if not app.is_admin() then raise exception 'Only the administrator can change the fleet status'; end if;
  if p_status not in ('In fleet','Out of fleet') then raise exception 'Status must be In fleet or Out of fleet'; end if;
  select * into v from vehicles where id = p_vehicle for update;
  if not found then raise exception 'Vehicle not found'; end if;
  if v.ownership <> 'Own' then raise exception 'Only our own vehicles can be changed here'; end if;
  if v.sold_on is not null then raise exception 'This vehicle is sold'; end if;
  if v.fleet_status = p_status then raise exception 'It is already %', p_status; end if;
  if p_status = 'Out of fleet' and v.fleet_status not in ('In fleet','Rented to Fala Road') then raise exception 'This vehicle is not in the fleet'; end if;
  if p_status = 'In fleet' and v.fleet_status <> 'Out of fleet' then raise exception 'This vehicle is not out of the fleet'; end if;
  select email into em from app_users where id = auth.uid();
  update vehicles set fleet_status = p_status, board_note = case when p_status = 'Out of fleet' then nt else board_note end, updated_at = now(), updated_by = auth.uid() where id = v.id;
  insert into change_log(by_user, by_email, kind, vehicle_id, summary, details)
  values (auth.uid(), em, 'vehicle', v.id, format('%s: %s', v.number, case when p_status = 'Out of fleet' then 'out of the fleet' else 'back in the fleet' end),
    jsonb_build_object('from', v.fleet_status, 'to', p_status, 'note', nt));
  return jsonb_build_object('ok', true);
end $f$;

revoke all on function public.edit_vehicle_main(bigint,text,text,text,text,text,text) from public, anon;
grant execute on function public.edit_vehicle_main(bigint,text,text,text,text,text,text) to authenticated;
revoke all on function public.set_vehicle_status(bigint,text,text) from public, anon;
grant execute on function public.set_vehicle_status(bigint,text,text) to authenticated;
