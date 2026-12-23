-- 23 Dec 2026: the Editor gets the same vehicle card as the Admin. Only main information changes wait for approval.
-- Additive for the live page: change_number is untouched; the test page calls change_tag_number.
alter table public.machine_change_requests drop constraint if exists machine_change_requests_field_check;
alter table public.machine_change_requests add constraint machine_change_requests_field_check
  check (field = any (array['number','engine_no','owner','paper_ref','sensor_1','sensor_2','tracking','paper_note','paper_na','registration_emirate','mortgage']));

do $mig$
declare d text; o text;
  function_missing constant text := 'expected text not found';
begin
  -- paper choices: Admin and Editor
  select pg_get_functiondef('public.set_paper_prefs(bigint,jsonb)'::regprocedure) into d;
  o := d; d := replace(d, 'app.is_admin()', 'app.can_edit()'); d := replace(d, 'Only the Admin can change paper boxes', 'You are not allowed to change paper boxes');
  if d = o then raise exception '% (paper prefs)', function_missing; end if; execute d;

  -- tags and numbers on a vehicle: saved at once for the Editor too
  select pg_get_functiondef('public.change_number(text,bigint,bigint,bigint,text,text,text)'::regprocedure) into d;
  o := d; d := replace(d, 'FUNCTION public.change_number(', 'FUNCTION public.change_tag_number(');
  d := replace(d, 'adm boolean := app.is_admin();', 'adm boolean := app.is_admin() or (p_vehicle is not null and p_person is null and app.can_edit());');
  if d = o then raise exception '% (tags)', function_missing; end if; execute d;

  -- main information: the Editor's changes become requests
  select pg_get_functiondef('public.edit_vehicle_main(bigint,text,text,text,text,text,text)'::regprocedure) into d;
  o := d; d := replace(d, $a$if not app.is_admin() then raise exception 'Only the administrator can change these details'; end if;$a$,
    $b$if not app.can_edit() then raise exception 'You are not allowed to change these details'; end if;$b$);
  if d = o then raise exception '% (main 1)', function_missing; end if;
  o := d; d := replace(d, '  update vehicles set owner = no_', $c$  if not coalesce(app.is_admin(), false) then
    if upper(coalesce(v.engine_no,'')) in ('NA','N/A') and ng is null then chg := chg - 'engine_no'; end if;
    if chg = '{}'::jsonb then raise exception 'Nothing changed'; end if;
    if exists (select 1 from machine_change_requests r where r.vehicle_id = v.id and r.status = 'pending'
        and r.field in (select case k when 'registered_to' then 'owner' when 'emirate' then 'registration_emirate' else k end from jsonb_object_keys(chg) k)) then
      raise exception 'A change of this detail is already waiting for approval'; end if;
    insert into machine_change_requests(vehicle_id, field, label, old_value, new_value, reason, requested_by, requested_email)
    select v.id, case k when 'registered_to' then 'owner' when 'emirate' then 'registration_emirate' else k end,
      case k when 'registered_to' then 'Registered to' when 'emirate' then 'Registration Emirate' when 'number' then 'Plate or asset no.' when 'engine_no' then 'Engine no.' else 'Mortgage' end,
      val->>0, val->>1, rs, auth.uid(), em from jsonb_each(chg) as j(k, val);
    insert into change_log(by_user, by_email, kind, vehicle_id, summary, details)
    values (auth.uid(), em, 'vehicle', v.id, format('%s: main information change sent for approval (%s)', v.number, (select string_agg(k, ', ') from jsonb_object_keys(chg) k)),
      jsonb_build_object('changes', chg, 'reason', rs, 'sent_for_approval', true));
    return jsonb_build_object('ok', true, 'requested', (select count(*) from jsonb_object_keys(chg)));
  end if;
  update vehicles set owner = no_$c$);
  if d = o then raise exception '% (main 2)', function_missing; end if; execute d;

  -- approving the two new kinds of request
  select pg_get_functiondef('public.decide_machine_request(bigint,boolean,text)'::regprocedure) into d;
  o := d; d := replace(d, $e$elsif r.field='sensor_1' then$e$, $f$elsif r.field='registration_emirate' then update vehicles set registration_emirate=r.new_value, updated_at=now(), updated_by=auth.uid() where id=v.id;
   elsif r.field='mortgage' then update vehicles set mortgage=r.new_value, updated_at=now(), updated_by=auth.uid() where id=v.id;
   elsif r.field='sensor_1' then$f$);
  if d = o then raise exception '% (decide)', function_missing; end if; execute d;
end $mig$;

revoke all on function public.change_tag_number(text,bigint,bigint,bigint,text,text,text) from public, anon;
grant execute on function public.change_tag_number(text,bigint,bigint,bigint,text,text,text) to authenticated;

-- plate, engine no. and Registered to never save directly for the Editor
do $mig$
declare d text; o text;
begin
  select pg_get_functiondef('public.change_tag_number(text,bigint,bigint,bigint,text,text,text)'::regprocedure) into d;
  o := d; d := replace(d, 'p_person is null and app.can_edit());', 'p_person is null and app.can_edit() and p_field not in (''number'',''engine_no'',''owner''));');
  if d = o then raise exception 'missing'; end if; execute d;
end $mig$;
