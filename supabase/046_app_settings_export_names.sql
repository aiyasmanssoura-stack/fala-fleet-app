-- 29 Dec 2026: export file names chosen in the app (Settings > Export file names). Everyone reads, the administrator saves.
create table if not exists public.app_settings (
  key text primary key,
  value jsonb not null,
  updated_at timestamptz not null default now(),
  updated_by uuid
);
alter table public.app_settings enable row level security;
drop policy if exists app_settings_read on public.app_settings;
create policy app_settings_read on public.app_settings for select to authenticated using (true);
revoke all on public.app_settings from anon, authenticated;
grant select on public.app_settings to authenticated;

create or replace function public.set_export_names(p_value jsonb)
returns jsonb language plpgsql security definer set search_path to 'public' as $f$
declare em text; old jsonb;
begin
  if not app.is_admin() then raise exception 'Only the administrator can change the file names'; end if;
  if p_value is null or jsonb_typeof(p_value) <> 'object' or length(p_value::text) > 8000 then raise exception 'Bad file name settings'; end if;
  select value into old from app_settings where key = 'export_names';
  insert into app_settings(key, value, updated_at, updated_by) values ('export_names', p_value, now(), auth.uid())
    on conflict (key) do update set value = excluded.value, updated_at = now(), updated_by = excluded.updated_by;
  select email into em from app_users where id = auth.uid();
  insert into change_log(by_user, by_email, kind, summary, details)
  values (auth.uid(), em, 'settings', 'Export file names changed', jsonb_build_object('changes', jsonb_build_object('export_names', jsonb_build_array(old, p_value))));
  return jsonb_build_object('ok', true);
end $f$;
revoke all on function public.set_export_names(jsonb) from public, anon;
grant execute on function public.set_export_names(jsonb) to authenticated;
