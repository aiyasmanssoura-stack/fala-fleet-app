-- 27 Dec 2026: only Admin, Editor and Manager read the daily truck locations.
-- Undo: the same three lines with using (true).
alter policy loc_days_read on public.loc_days using (app.can_see_gps());
alter policy loc_boxes_read on public.loc_boxes using (app.can_see_gps());
alter policy loc_options_read on public.loc_options using (app.can_see_gps());
