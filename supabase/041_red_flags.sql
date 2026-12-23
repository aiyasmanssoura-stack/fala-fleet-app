-- Red flags the Admin puts on a machine. Additive: a new table only.
create table public.red_flags (
  id bigint generated always as identity primary key,
  vehicle_id bigint not null references public.vehicles(id),
  reason text not null check (length(trim(reason)) > 0),
  raised_by uuid default auth.uid(),
  raised_at timestamptz not null default now(),
  cleared_at timestamptz
);
create unique index red_flags_one_open on public.red_flags (vehicle_id) where cleared_at is null;
alter table public.red_flags enable row level security;
revoke all on public.red_flags from anon, authenticated;
grant select, insert, update on public.red_flags to authenticated;
create policy red_flags_read on public.red_flags for select to authenticated using (app.is_member());
create policy red_flags_add on public.red_flags for insert to authenticated with check (app.is_admin());
create policy red_flags_change on public.red_flags for update to authenticated using (app.is_admin()) with check (app.is_admin());
