# Supabase setup for the math study pages

The site remains static on GitHub Pages. Authentication and per-account records
are supplied by Supabase. Until configured, every reading position, checkbox,
and note continues to save locally; the sign-in control is disabled and says so.

## Connect the service

1. Create a Supabase project in your own account.
2. Run `supabase/migrations/202612140001_math_progress.sql` in the SQL editor
   (or apply it with the Supabase CLI). It creates the tables, owner-only read
   policies, append-only edit history, and a revision-checked write function.
3. In GitHub Developer settings, register an OAuth App. Use your website as the
   homepage and the callback URL shown by Supabase’s GitHub provider settings
   (`https://YOUR-PROJECT.supabase.co/auth/v1/callback`). No repository scopes are
   requested by the website.
4. Enable GitHub in Supabase Authentication → Sign In / Providers. Put the
   GitHub OAuth client ID and secret **there**, never in this repository.
5. In Authentication URL Configuration, set the production Site URL and add
   exact redirect URLs for both pages:
   - `https://numberswithdan.github.io/fractal-roadmap/`
   - `https://numberswithdan.github.io/academics/graduate-math.html`
   - For local testing, the corresponding paths at `http://127.0.0.1:8878`.
   Use the actual domain/case used to visit the site. PKCE login returns to the
   same browser and page where it started.
6. Fill `assets/js/supabase-config.js` with the project HTTPS URL and its public
   **publishable** key. An older `anon` key is also supported. These are public
   client configuration, not administrative credentials. Never use a secret or
   service-role key. The frontend currently accepts hosted `*.supabase.co` URLs.
7. Run `python scripts/build_math_pages.py`, review locally, and publish through
   the existing GitHub workflow when ready. No Supabase credentials are required
   for local reading and progress.

Supabase SDK 2.120.0 is vendored with its MIT license under
`assets/vendor/supabase/`; it loads only when public configuration is present.
Source: https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2.120.0/dist/umd/supabase.js

## Data and migration behavior

- The original `fractal-roadmap-progress-v1` entry is the guest workspace. Signing
  in does not overwrite it. Account caches and durable outgoing queues use
  separate keys suffixed with the authenticated user UUID.
- First sign-in offers to add the browser’s guest progress. You can instead
  retain the account state. A disagreement with existing cloud data is a visible
  conflict, not an automatic union of checked boxes.
- Both current study pages share source IDs, book positions, scoped reading
  statuses, topic/project notes and checkmarks. Reading never auto-completes a
  topic. The archived React workspace is not an account-aware editing surface.
- Writes save locally immediately and queue for sync after a short debounce.
  Opening/focusing a page and a 30-second foreground poll retrieve changes from
  other devices. This is periodic automatic sync, not realtime collaboration.
- Each leaf field is revision checked by a transactional RPC. Explicit false,
  empty strings, and deletions propagate. Conflicting edits remain in the local
  queue and show both versions until you choose one. Later edits do not silently
  overwrite the other device’s text.
- Every accepted revision is retained in `math_progress_history`. To recover an
  older note, query that table for the account/path and revision in the Supabase
  dashboard. This is an edit history, not a substitute for provider backups.
- Signing out switches back to guest data. Account caches remain on that browser
  to support offline work; sign out and clear site data on a shared computer.
- Existing JSON import/export remains as a secondary backup. Its original merge
  semantics are unchanged; live synchronization uses a separate revision model.

## Required checks before enabling production login

The automated sync tests use a fake revision server and verify concurrency,
queues, unchecks, note conflicts, reading positions and account separation. They
are not a live OAuth/Supabase integration test. On the configured project verify:

1. GitHub login, denied login, callback handling, reload and sign-out.
2. Guest adoption and skipping adoption, preserving the original guest bytes.
3. Two real accounts: neither can select or write the other’s records, including
   direct API requests. Anonymous requests must not read or write study data.
4. Two browsers on one account: page number and notes sync; unchecking propagates;
   simultaneous note edits show a conflict, and both revisions remain recoverable.
5. Offline edits, reload, reconnect and queued write retries; sign-out while a
   request is pending; account switching; legacy JSON import/export.
6. PDF page resume uses a viewer page number only when selected. Printed pages,
   Roman-numbered prefaces, edition changes and sections remain manual locations;
   the site does not inspect or host copyrighted PDFs.

Official references:
- https://supabase.com/docs/guides/auth/social-sign-in/auth-github
- https://supabase.com/docs/guides/auth/sessions/pkce-flow
- https://supabase.com/docs/guides/database/postgres/row-level-security
- https://supabase.com/docs/guides/getting-started/api-keys

### Local SQL verification

The migration was also executed in PGlite (a local PostgreSQL runtime), testing
owner-only reads, anonymous denial, RPC-only writes, stale revisions, history
and unsafe-path rejection. This checks the SQL but does not replace a live
Supabase/OAuth test. To repeat without adding site dependencies:

```powershell
npm install --prefix tmp/math-study-review/db-test --no-audit --no-fund @electric-sql/pglite
node scripts/test_math_database.cjs ../tmp/math-study-review/db-test/node_modules/@electric-sql/pglite
```
