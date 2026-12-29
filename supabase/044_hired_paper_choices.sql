-- 044: hired machines get Chase / Show only / Not applicable. Item 'dpass' = the driver (name and pass).
-- suppliers.own_papers: the supplier renews its own papers, so its machines start as Not applicable.
alter table public.paper_prefs drop constraint paper_prefs_item_check;
alter table public.paper_prefs add constraint paper_prefs_item_check check (item in ('reg','ins','amia','fuj','fnrc','equip','airside','tahseel','masar','rta','aber','sensor','dpass'));
alter table public.suppliers add column own_papers boolean not null default false;
-- the supplier itself is marked by name in the live database (no names in this public repo)
