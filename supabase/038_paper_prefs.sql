-- 038_paper_prefs.sql (23 Dec 2026). Per vehicle: Chase / Show only / Hidden for each paper or tag.
-- Additive only. No row = the app behaves as before. Admin saves through set_paper_prefs.
create table public.paper_prefs (
  vehicle_id bigint not null references public.vehicles(id) on delete cascade,
  item text not null check (item in ('reg','ins','amia','fuj','fnrc','equip','airside','tahseel','masar','rta','aber','sensor')),
  mode text not null check (mode in ('chase','show','hide')),
  updated_at timestamptz not null default now(),
  updated_by uuid,
  primary key (vehicle_id, item)
);
alter table public.paper_prefs enable row level security;
revoke all on public.paper_prefs from anon, authenticated;
grant select on public.paper_prefs to authenticated;
create policy paper_prefs_read on public.paper_prefs for select to authenticated using (app.is_member());

-- p_prefs: {"fuj":"show","aber":null}; null removes the choice (back to the normal behaviour)
create function public.set_paper_prefs(p_vehicle bigint, p_prefs jsonb) returns jsonb
language plpgsql security definer set search_path to 'public' as $$
declare v vehicles%rowtype; k text; m text; em text;
begin
  if not coalesce(app.is_admin(), false) then raise exception 'Only the Admin can change paper boxes'; end if;
  select * into v from vehicles where id = p_vehicle;
  if not found then raise exception 'Vehicle not found'; end if;
  for k, m in select key, value from jsonb_each_text(p_prefs) loop
    if m is null then delete from paper_prefs where vehicle_id = p_vehicle and item = k;
    else insert into paper_prefs(vehicle_id, item, mode, updated_by) values (p_vehicle, k, m, auth.uid())
      on conflict (vehicle_id, item) do update set mode = excluded.mode, updated_at = now(), updated_by = auth.uid();
    end if;
  end loop;
  select email into em from app_users where id = auth.uid();
  insert into change_log(by_user, by_email, kind, vehicle_id, summary, details)
  values (auth.uid(), em, 'paper', p_vehicle, format('%s: paper boxes changed', v.number), p_prefs);
  return jsonb_build_object('ok', true);
end $$;
revoke all on function public.set_paper_prefs(bigint, jsonb) from public, anon;
grant execute on function public.set_paper_prefs(bigint, jsonb) to authenticated;
