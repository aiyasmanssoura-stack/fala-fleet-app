-- 23 Dec 2026: completed projects (additive)
alter table public.projects add column if not exists completed_on date;
alter table public.projects drop constraint if exists projects_status_chk;
alter table public.projects add constraint projects_status_chk check (status = any (array['current','archived','completed']));

create or replace function public.complete_project(p_project bigint, p_on date) returns jsonb
language plpgsql security definer set search_path to 'public' as $$
declare p projects%rowtype; em text;
begin
  if not app.is_admin() then raise exception 'Only an Admin can mark a project completed'; end if;
  select * into p from projects where id = p_project for update;
  if not found then raise exception 'Project not found'; end if;
  update projects set status = case when p_on is null then 'current' else 'completed' end, completed_on = p_on where id = p_project;
  select email into em from app_users where id = auth.uid();
  insert into change_log(by_user,by_email,kind,summary,details) values(auth.uid(),em,'project',
    case when p_on is null then format('%s: project reopened', p.name) else format('%s: project completed on %s', p.name, p_on) end,
    jsonb_build_object('project_id', p_project, 'old_status', p.status, 'completed_on', p_on));
  return jsonb_build_object('ok', true);
end $$;
revoke all on function public.complete_project(bigint, date) from public, anon;
grant execute on function public.complete_project(bigint, date) to authenticated;
