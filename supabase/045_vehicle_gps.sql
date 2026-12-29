-- 29 Dec 2026: the administrator sets a vehicle's GPS choice from the card (Papers > Main information > Edit)
create or replace function public.set_vehicle_gps(p_vehicle bigint, p_gps text)
returns jsonb language plpgsql security definer set search_path to 'public' as $f$
declare v vehicles%rowtype; em text;
begin
  if not app.is_admin() then raise exception 'Only the administrator can change the GPS'; end if;
  if p_gps is null or p_gps not in ('Active','UD Active','Not installed','No') then raise exception 'Unknown GPS choice'; end if;
  select * into v from vehicles where id = p_vehicle for update;
  if not found then raise exception 'Vehicle not found'; end if;
  if v.ownership <> 'Own' then raise exception 'Only our own vehicles can be changed here'; end if;
  if v.gps is not distinct from p_gps then raise exception 'Nothing changed'; end if;
  select email into em from app_users where id = auth.uid();
  update vehicles set gps = p_gps, updated_at = now(), updated_by = auth.uid() where id = v.id;
  insert into change_log(by_user, by_email, kind, vehicle_id, summary, details)
  values (auth.uid(), em, 'vehicle', v.id, format('%s: GPS changed', v.number),
    jsonb_build_object('changes', jsonb_build_object('gps', jsonb_build_array(v.gps, p_gps))));
  return jsonb_build_object('ok', true);
end $f$;
revoke all on function public.set_vehicle_gps(bigint,text) from public, anon;
grant execute on function public.set_vehicle_gps(bigint,text) to authenticated;
