-- 035: "Other documents" (DCD) is chosen per person, not given to everyone.
--  * set_person_other_docs(person, on): Admin only. on = a current DCD record in state Empty (listed as Not recorded until a date is added);
--    off = Does not apply (NA). Logged.
--  * add_person gets one more argument p_dcd (default false): tick = the new person gets the Empty DCD record.
create or replace function public.set_person_other_docs(p_person bigint, p_on boolean)
returns jsonb language plpgsql security definer set search_path to 'public' as $f$
declare tid bigint; pe people%rowtype; cur papers%rowtype; em text; want text;
begin
  if not app.is_admin() then raise exception 'Only the administrator can change this'; end if;
  select * into pe from people where id=p_person for update;
  if not found then raise exception 'Person not found'; end if;
  select id into tid from paper_types where name='Diesel Tanker Permit (DCDD)' and applies_to='person';
  if tid is null then raise exception 'Paper type not found'; end if;
  want := case when p_on then 'Empty' else 'NA' end;
  select * into cur from papers where person_id=p_person and paper_type_id=tid and is_current for update;
  if found then
    if p_on and cur.state <> 'NA' then return jsonb_build_object('ok',true,'unchanged',true); end if;
    if not p_on and cur.state = 'NA' then return jsonb_build_object('ok',true,'unchanged',true); end if;
    if not p_on and cur.state = 'Date' then raise exception 'This person has a DCD date. Remove the date first, then set Does not apply.'; end if;
    update papers set is_current=false, updated_at=now(), updated_by=auth.uid() where id=cur.id;
  end if;
  insert into papers(paper_type_id,person_id,state,is_current,updated_at,updated_by) values(tid,p_person,want,true,now(),auth.uid());
  select email into em from app_users where id=auth.uid();
  insert into change_log(by_user,by_email,kind,summary,details) values(auth.uid(),em,'paper',
    format('%s: Other documents (DCD) %s',pe.passport_name,case when p_on then 'added (not recorded yet)' else 'set to Does not apply' end),
    jsonb_build_object('person_id',p_person,'type',tid,'state',want));
  return jsonb_build_object('ok',true,'state',want);
end $f$;
revoke all on function public.set_person_other_docs(bigint,boolean) from public, anon;
grant execute on function public.set_person_other_docs(bigint,boolean) to authenticated;

drop function if exists public.add_person(text,text,text,text,text,text,date,text);
create or replace function public.add_person(p_name text, p_section text, p_role text, p_employer text, p_emp text, p_code text, p_start date, p_note text, p_dcd boolean default false)
returns jsonb language plpgsql security definer set search_path to 'public' as $f$
declare nm text; rl text; em text; newid bigint; ee text; tid bigint;
begin
 if not app.is_admin() then raise exception 'Only the administrator can add a driver'; end if;
 nm := regexp_replace(trim(coalesce(p_name,'')),'\s+',' ','g'); rl := nullif(trim(coalesce(p_role,'')),'');
 if nm = '' then raise exception 'Enter the name as on the passport'; end if;
 if rl is null then raise exception 'Enter the role'; end if;
 if p_section not in ('Drivers','Operators','Staff') then raise exception 'Choose Drivers, Operators or Staff'; end if;
 if exists(select 1 from people where lower(regexp_replace(trim(passport_name),'\s+',' ','g'))=lower(nm)) then raise exception '% is already on the list', nm; end if;
 ee := nullif(trim(coalesce(p_emp,'')),'');
 if ee is not null and exists(select 1 from people where employee_no=ee) then raise exception 'Employee no. % is already used', ee; end if;
 insert into people(passport_name,code,role,section,status,employee_no,employer,start_date,note,updated_at,updated_by)
 values(nm,nullif(trim(coalesce(p_code,'')),''),rl,p_section,'Active',ee,nullif(trim(coalesce(p_employer,'')),''),p_start,nullif(trim(coalesce(p_note,'')),''),now(),auth.uid()) returning id into newid;
 if coalesce(p_dcd,false) then
   select id into tid from paper_types where name='Diesel Tanker Permit (DCDD)' and applies_to='person';
   if tid is not null then insert into papers(paper_type_id,person_id,state,is_current,updated_at,updated_by) values(tid,newid,'Empty',true,now(),auth.uid()); end if;
 end if;
 select email into em from app_users where id=auth.uid();
 insert into change_log(by_user,by_email,kind,summary,details) values(auth.uid(),em,'person',format('%s: added as %s (%s)',nm,rl,p_section),
  jsonb_build_object('person_id',newid,'role',rl,'section',p_section,'employer',p_employer,'employee_no',ee,'start',p_start,'dcd',coalesce(p_dcd,false)));
 return jsonb_build_object('ok',true,'id',newid,'name',nm);
end $f$;
revoke all on function public.add_person(text,text,text,text,text,text,date,text,boolean) from public, anon;
grant execute on function public.add_person(text,text,text,text,text,text,date,text,boolean) to authenticated;
