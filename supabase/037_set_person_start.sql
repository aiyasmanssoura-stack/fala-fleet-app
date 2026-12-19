-- 037 Person start date (19 Dec 2026). Admin only. Separate small function; edit_person_details is untouched.
create or replace function public.set_person_start(p_person bigint, p_start date)
returns jsonb language plpgsql security definer set search_path to 'public' as $f$
declare o people%rowtype; em text;
begin
  if not app.is_admin() then raise exception 'Only the administrator can change the start date'; end if;
  select * into o from people where id = p_person for update;
  if not found then raise exception 'Person not found'; end if;
  if o.start_date is not distinct from p_start then return jsonb_build_object('ok', true, 'changed', false); end if;
  update people set start_date = p_start, updated_at = now(), updated_by = auth.uid() where id = p_person;
  select email into em from app_users where id = auth.uid();
  insert into change_log(by_user, by_email, kind, summary, details)
  values (auth.uid(), em, 'person', format('%s: start date changed (%s -> %s)', o.passport_name, coalesce(o.start_date::text,'empty'), coalesce(p_start::text,'empty')),
    jsonb_build_object('person_id', p_person, 'old', o.start_date, 'new', p_start));
  return jsonb_build_object('ok', true, 'changed', true);
end $f$;
revoke all on function public.set_person_start(bigint, date) from public, anon;
grant execute on function public.set_person_start(bigint, date) to authenticated;
