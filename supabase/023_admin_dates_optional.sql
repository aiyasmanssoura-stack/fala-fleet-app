-- 1 Dec 2026 (his rule): "every where the admin can put info without date".
-- An Admin may leave these dates empty: site arrival (change_site), trailer start (change_trailer),
-- leave start / last working day (edit_person_details is Admin-only already). Editors still must give the date.
-- Expiry dates of papers stay required (a renewal is its expiry date).
DO $mig$
declare d text; n int;
begin
  d := pg_get_functiondef('public.change_site'::regproc);
  n := length(d);
  d := replace(d, $a$if p_start is null then raise exception 'Choose the arrival date'; end if;$a$, $a$if p_start is null and not app.is_admin() then raise exception 'Choose the arrival date'; end if;$a$);
  d := replace(d, $a$v.number,coalesce(oldname,'nowhere'),newname,p_start)$a$, $a$v.number,coalesce(oldname,'nowhere'),newname,coalesce(p_start::text,'date not known'))$a$);
  if length(d) = n then raise exception 'change_site not patched'; end if;
  execute d;

  d := pg_get_functiondef('public.change_trailer'::regproc);
  n := length(d);
  d := replace(d, $a$if p_start is null then raise exception 'Choose the start date'; end if;$a$, $a$if p_start is null and not app.is_admin() then raise exception 'Choose the start date'; end if;$a$);
  d := replace(d, $a$coalesce(nt.number,'none'), p_start)$a$, $a$coalesce(nt.number,'none'), coalesce(p_start::text,'date not known'))$a$);
  if length(d) = n then raise exception 'change_trailer not patched'; end if;
  execute d;

  d := pg_get_functiondef('public.edit_person_details'::regproc);
  n := length(d);
  d := replace(d, $a$ if p_status='Left' and p_left is null then raise exception 'Enter the last working day'; end if;$a$, '');
  d := replace(d, $a$ if p_status='On Leave' and p_leave_from is null then raise exception 'Enter when the leave started'; end if;$a$, '');
  if length(d) = n then raise exception 'edit_person_details not patched'; end if;
  execute d;
end $mig$;
