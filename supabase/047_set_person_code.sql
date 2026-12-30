-- 047 Person code from the Edit window (30 Dec 2026). Admin only. Separate small function; edit_person_details is untouched.
create or replace function public.set_person_code(p_person bigint, p_code text)
returns jsonb language plpgsql security definer set search_path to 'public' as $f$
declare o people%rowtype; em text; c text := nullif(regexp_replace(trim(coalesce(p_code,'')), '\s+', ' ', 'g'), ''); other text;
begin
  if not app.is_admin() then raise exception 'Only the administrator can change the code'; end if;
  select * into o from people where id = p_person for update;
  if not found then raise exception 'Person not found'; end if;
  if o.code is not distinct from c then return jsonb_build_object('ok', true, 'changed', false); end if;
  if length(c) > 20 then raise exception 'The code is too long'; end if;
  if c is not null and upper(c) not in ('NA','N/A','?') then
    select passport_name into other from people where id <> p_person and status <> 'Left' and upper(trim(code)) = upper(c) limit 1;
    if other is not null then raise exception 'Code % is already used by %', c, other; end if;
  end if;
  update people set code = c, updated_at = now(), updated_by = auth.uid() where id = p_person;
  select email into em from app_users where id = auth.uid();
  insert into change_log(by_user, by_email, kind, summary, details)
  values (auth.uid(), em, 'person', format('%s: code changed (%s -> %s)', o.passport_name, coalesce(o.code,'empty'), coalesce(c,'empty')),
    jsonb_build_object('person_id', p_person, 'old', o.code, 'new', c));
  return jsonb_build_object('ok', true, 'changed', true);
end $f$;
revoke all on function public.set_person_code(bigint, text) from public, anon;
grant execute on function public.set_person_code(bigint, text) to authenticated;
