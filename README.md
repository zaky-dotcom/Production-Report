# Production-Report

ProdTrack records daily manufacturing totals and defects. It calculates good units as total units minus defective units, and reports good units as a percentage of total units (0% when no units were produced).

The Netlify site serves the dashboard from `public/` and uses `/api/production` to calculate and save records in Netlify Database. The schema lives in `db/schema.ts`; its migrations are applied on deploy. The original Flask source is retained as a reference and is not used by the deployed site. Existing SQLite records are not imported automatically.
