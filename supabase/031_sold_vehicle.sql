-- 031 Sold vehicle (18 Dec 2026). Admin only. A sold own vehicle leaves the fleet (fleet_status 'Out of fleet'),
-- keeps every record, gets the buyer, sale date and new registration details. A coupled trailer is sold with it or uncoupled.
alter table vehicles add column if not exists sold_on date;
alter table vehicles add column if not exists sold_to text;

create or replace function public.mark_vehicle_sold(
  p_vehicle bigint, p_buyer text, p_date date, p_owner text, p_emirate text, p_number text, p_with_trailer boolean)
returns jsonb language plpgsql security definer set search_path to 'public' as $f$
declare v vehicles%rowtype; x vehicles%rowtype; k vehicles%rowtype; ids bigint[]; i bigint; em text;
  buyer text := nullif(trim(coalesce(p_buyer,'')),''); own text := nullif(trim(coalesce(p_owner,'')),'');
  emi text := nullif(trim(coalesce(p_emirate,'')),''); nn text := nullif(regexp_replace(trim(coalesce(p_number,'')),'\s+',' ','g'),'');
  sold text[] := '{}'; freed text[] := '{}'; dg text;
begin
  if not app.is_admin() then raise exception 'Only the administrator can mark a vehicle as sold'; end if;
  select * into v from vehicles where id = p_vehicle for update;
  if not found then raise exception 'Vehicle not found'; end if;
  if v.ownership <> 'Own' or v.fleet_status not in ('In fleet','Rented to Fala Road') then raise exception 'Only a vehicle in our fleet, or rented out to Fala Road, can be marked as sold'; end if;
  if buyer is null then raise exception 'Enter the buyer'; end if;
  if p_date is null then raise exception 'Choose the sale date'; end if;
  if nn is not null and nn is distinct from v.number then
    if exists (select 1 from vehicles y where y.id <> v.id and lower(replace(y.number,' ','')) = lower(replace(nn,' ',''))) then raise exception '% is already in the registry', nn; end if;
  end if;
  ids := array[v.id];
  if coalesce(p_with_trailer,false) then
    ids := ids || coalesce((select array_agg(id) from vehicles where pulled_by_id = v.id), '{}');
  end if;
  select email into em from app_users where id = auth.uid();
  for k in select * from vehicles where pulled_by_id = v.id for update loop
    insert into coupling_history(trailer_id, truck_id, from_date, to_date, note, created_by)
    values (k.id, v.id, k.pulled_since, p_date, case when k.id = any(ids) then 'Sold with the truck' else 'Truck sold, trailer stays' end, auth.uid());
    update vehicles set pulled_by_id = null, pulled_since = null where id = k.id;
    if not (k.id = any(ids)) then freed := freed || k.number; end if;
  end loop;
  foreach i in array ids loop
    select * into x from vehicles where id = i for update;
    if x.pulled_by_id is not null then
      insert into coupling_history(trailer_id, truck_id, from_date, to_date, note, created_by) values (x.id, x.pulled_by_id, x.pulled_since, p_date, 'Sold', auth.uid());
    end if;
    if x.driver_id is not null then insert into board_history(vehicle_id, driver_id, from_date, to_date, note) values (x.id, x.driver_id, x.driver_since, p_date, 'Sold'); end if;
    if x.site_id is not null then insert into board_history(vehicle_id, site_id, from_date, to_date, note) values (x.id, x.site_id, x.site_since, p_date, 'Sold'); end if;
    update vehicles set fleet_status = 'Out of fleet', pulled_by_id = null, pulled_since = null, driver_id = null, driver_since = null, second_driver_id = null,
      site_id = null, site_since = null, sold_on = p_date, sold_to = buyer, owner = coalesce(own, buyer),
      registration_emirate = coalesce(emi, registration_emirate),
      number = case when x.id = v.id then coalesce(nn, number) else number end,
      board_note = 'Sold ' || to_char(p_date,'DD Mon YYYY') || ' to ' || buyer, updated_at = now(), updated_by = auth.uid()
    where id = x.id;
    sold := sold || x.number;
    insert into change_log(by_user, by_email, kind, vehicle_id, summary, details)
    values (auth.uid(), em, 'vehicle', x.id, format('%s: sold to %s on %s, out of the fleet', x.number, buyer, p_date),
      jsonb_build_object('buyer', buyer, 'sale_date', p_date, 'registered_to', coalesce(own, buyer), 'emirate', emi, 'old_number', x.number,
        'new_number', case when x.id = v.id then nn end, 'with_trailer', coalesce(p_with_trailer,false)));
  end loop;
  return jsonb_build_object('ok', true, 'sold', to_jsonb(sold), 'trailer_freed', to_jsonb(freed));
end $f$;
revoke all on function public.mark_vehicle_sold(bigint,text,date,text,text,text,boolean) from public, anon;
grant execute on function public.mark_vehicle_sold(bigint,text,date,text,text,text,boolean) to authenticated;
