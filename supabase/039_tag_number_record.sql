-- 039_tag_number_record.sql (23 Dec 2026). change_number: the Admin can type a tag number
-- (Aber, Tahseel, Masar, Sharjah RTA) when there is no record yet or the record says NA.
do $do$
declare d text;
 a_old text := $o$if not found then raise exception 'This paper has no record yet. Enter its date first (Renew).'; end if;$o$;
 a_new text := $n$if not found then
     if adm and p_field = 'paper_note' and p_vehicle is not null and nv is not null
        and lbl in ('Aber Registered','Tahseel Sharjah','Masar Sharjah','Sharjah RTA Reg') then
       insert into papers(paper_type_id, vehicle_id, state, updated_by) values (p_type, p_vehicle, 'Empty', auth.uid()) returning * into pr;
     else raise exception 'This paper has no record yet. Enter its date first (Renew).'; end if;
   end if;$n$;
 b_old text := $o$if p_field = 'paper_note' and pr.state = 'NA' then$o$;
 b_new text := $n$if p_field = 'paper_note' and pr.state = 'NA' and not (adm and lbl in ('Aber Registered','Tahseel Sharjah','Masar Sharjah','Sharjah RTA Reg')) then$n$;
begin
  select pg_get_functiondef('public.change_number'::regproc) into d;
  if position(a_old in d) = 0 or position(b_old in d) = 0 then raise exception 'text not found'; end if;
  execute replace(replace(d, a_old, a_new), b_old, b_new);
end $do$;
