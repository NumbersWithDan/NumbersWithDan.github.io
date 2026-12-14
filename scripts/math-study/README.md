# Math study pages

These pages are built locally and remain ordinary GitHub Pages HTML/JS/CSS:

- `/fractal-roadmap/`: 17 named topics with scoped literature, 68 core learning outcomes, and 7 optional specialization outcomes.
- `/academics/graduate-math.html`: the broader optional reference.
- `/fractal-roadmap/legacy.html`: the original full exported workspace, with a return link.

## Source and build

The checkout originally had a Next.js static export (`fractal-roadmap/_next/`),
an independently authored `up-next.js`, and no `package.json`, Next config, or
React source. The nearby `Math_Tracker` directory was also empty when checked.
There is no recoverable Next build command in this checkout. The existing site
is served directly from the repository root; `.nojekyll` preserves `_next/`.

The original export is preserved in `legacy.html`. No `_next` assets were edited.
The old `up-next.js` is retained for historical reference but no longer loaded.
The existing `#up-next` card is driven directly by a validated goal-dependency
graph. It follows an available core goal in the selected city, or a missing
connection preparing that city. No simulated clicks into React internals remain.

Edit:

- `scripts/math-study/study_guides.py`: topic names, main resources, scoped reading assignments and alternatives. This is the source for the resource-first workflow.
- `scripts/math-study/foundation_cities.json`: retained foundation examples and optional projects.
- `scripts/math-study/analysis_cities.py`: authored geometry, analysis, research, and elective lessons.
- `scripts/build_fractal_curriculum.py`: assembles the curriculum, includes the added analytic bridges, and validates/topologically orders dependencies.
- `scripts/render_fractal_topics.py`: map, city panels, assessments, and curriculum-review rendering.
- `scripts/math-study/roadmap.html`: the original five detailed lesson bodies, retained and reused by ID.
- `assets/data/math-study/fractal-curriculum.json` and `assets/js/fractal-curriculum.js`: generated catalogue/runtime data; edit the authored sources instead.
- `scripts/build_math_pages.py`: page shell, graduate subject introductions,
  opportunities, and catalogue rendering.
- `assets/data/math-study/legacy-catalog.json`: preserved catalogue, extracted once
  from the original export: 20 nodes, 29 resources, 9 projects, 7 Lean levels,
  and 7 original stages. IDs and labels are unchanged.
- `assets/js/math-progress.js`: shared storage logic; usable from browser and Node.
- `assets/js/math-study.js`: card advancement, controls, anchors, and counters.
- `assets/css/math-study.css` and `assets/css/fractal-atlas.css`: scoped layout, connected map, and responsive city panels; reuse the site's theme variables.

Run from the repository root:

```text
python scripts/build_math_pages.py
node --test scripts/test_math_progress.cjs
python scripts/test_fractal_examples.py
python scripts/check_math_pages.py
python -m http.server 8878 --bind 127.0.0.1
```

Commit generated HTML with its sources when ready. No dependency install or
deployment command is necessary. The shared Academics menu gets both links
before desktop dropdown/mobile menu initialization in `assets/js/main.js`.

## Progress compatibility

The key remains `fractal-roadmap-progress-v1`. The original object uses
`schemaVersion: 2` and `version: 2`; these are not bumped or rewritten on load.
All original and unknown keys are retained. The new path adds only:

```json
{
  "fractalStudy": {
    "version": 1,
    "completedMilestones": {},
    "notes": {}
  }
}
```

The five earlier research tasks retain their exact IDs and notes. New goals add
new flags in the same `fractalStudy.completedMilestones` map. Nothing is marked
complete on load: an export with the five earlier tasks checked now shows 5/68
core goals, without inferring credit for new foundations. All 177 original
tracker IDs remain editable in the graduate catalogue. Neither those flags nor
the seven new elective goals enter core completion or the core selector.

`fractalStudy.focusCity` optionally remembers the current city; null follows the
default route. It is additive and included in JSON backups. Recommended
prerequisites affect suggestions, not browsing or the ability to credit an
assessment you already know. Undoing a prerequisite does not erase later work.
Notes save on input, and writes read the latest stored object before changing a
field. A focused city can route through its missing prerequisite goals; it does
not require every city earlier in the display to be complete.

Import accepts a raw original tracker export. It merges object maps, unions
arrays, retains true completions, and keeps local scalar values on conflict.
`studyImportBackups` stores both sides of each import, so conflicting imported
notes and unknown fields remain recoverable. There is no destructive reset or
replace import. A malformed import or quota error leaves saved bytes intact.
Repeated large imports can grow backups; keep an exported file before importing.

The legacy React normalizer spreads unknown root keys, so it retains
`fractalStudy` and import backups. A small external `math-legacy-sync.js` reloads
the legacy page on external progress writes or restoration from the back/forward
cache, since its original provider reads storage only on mount. The new pages
update their controls in place on external progress writes.

Existing subject/project/Lean/resource/stage fragment IDs resolve on the graduate
page. Requests for those IDs on the old fractal route are forwarded there. The
five new step fragments open and scroll the correct panel. The old Next app
used in-memory tabs rather than stable URL routes; its tools remain in legacy.

## Content review

Opportunity sources were checked on December 4, 2026:

- https://arxiv.org/abs/2606.05565v1 (submitted June 4, 2026; 13 pages)
- https://arxiv.org/html/2606.05565v1 (equation 1.1 and Figure 1)
- https://arxiv.org/list/math.DS/recent (live discovery feed)
- https://www.maths.ox.ac.uk/groups/geometry/titles-and-abstracts
  (directory itself says last updated June 3, 2025; no listed event is advertised
  as upcoming or open)

Book/course links are retained reference material, not enrollment opportunities.
The old catalogue descriptions are preserved inside optional checklists; some
still call subjects “critical” in the old map, but they impose no locks or gates
in either new page.

## Initial two-page verification (before the city expansion)

- Seven Node regression tests pass: explicit order, undo, reload serialization,
  every optional milestone, legacy round trips, note conflicts, unknown fields,
  invalid imports, storage failures, and concurrent field updates.
- Static checks validate every local link/fragment and all 177 original
  milestone IDs, plus subject, resource, project, Lean, and stage anchors.
- Both pages were checked in a browser on desktop and at 390×844, in light and
  dark mode. The required card was advanced through all five steps, reloaded,
  undone, and synchronized across two tabs. Notes persisted after a focused
  textarea reload. Hints and solutions stayed collapsed until opened.
- The browser imported a synthetic schema-2 legacy export, displayed its notes
  and old checkmarks, re-exported/re-imported it, and preserved custom fields.
  The JSON file download/upload path was also exercised.
- Shared Academics navigation, mobile menu links, legacy subject redirects,
  cross-page step links, and the original workspace return link were checked.
- Both new pages have clean browser error logs. The archived React export
  still emits a hydration warning; this was also reproduced using the unchanged
  HEAD version of the old page. Its controls and data preservation were checked.
  Fixing the archived app internally would require its missing source.

Browser testing used only a new local port with synthetic fixtures; the live
site's browser storage was not accessed or changed. Synthetic fixtures were
removed after testing. No commit, push, or deployment was performed.

## City curriculum: plan and audit

The curriculum is about analysis **on** fractals (energy, Laplacians, spectra,
and diffusion), with fractal geometry as its entry point. It is not a course in
fractional calculus or primarily a gallery of Mandelbrot images.

The route has parallel foundations, a construction backbone, early research,
and optional specialty depth. Its structural review followed Kigami, Strichartz
and Barlow. A subsequent goal-level audit made these concrete revisions:

- Added an L² completeness proof, a closed-form-to-operator variational bridge,
  and a resistance/Arzelà–Ascoli compact-embedding proof. This closes otherwise
  hidden gaps between graph energies, continuum operators and compact resolvents.
- Added coercivity and existence reasoning to the Dirichlet goal, not only a
  matrix solve and uniqueness assertion.
- Raised advanced foundation effort estimates; not every task is a 90-minute
  exercise. Research milestones deliberately use project/revision time scales.
- Kept geometry to one core city and put full algebra, complex dynamics, deep
  GMT, probability specialties, Lean and fractafolds on elective lines.
- Made early research reachable after two IFS/covering tasks when Research Harbor
  is selected, rather than requiring the complete foundation syllabus.
- Distinguished raw 3/5 energy reduction from 5/3 renormalization, reference
  masses from graph vertex counts, positive A=-Δ from Δ, and interior formulas
  from boundary conditions. Nonzero normalization checks are explicitly required.
- Distinguished p.c.f. topology from a regular harmonic structure, and SG
  spectral decimation from tools available on general p.c.f. sets or carpets.
- Required proof/computation evidence and a literature/feedback cycle; completion
  does not certify novelty or exhaustive research-level expertise.

The on-page “Curriculum review” records these decisions for the learner. Each
city has scoped reading links; author notes, publisher books, and archived
course outlines are labeled by scope. References include:

- https://www.cambridge.org/core/books/analysis-on-fractals/1F169AC8661D831777E2F2869BCE8DF3
- https://www-an.acs.i.kyoto-u.ac.jp/~kigami/AOF.pdf (introductory partial notes)
- https://press.princeton.edu/books/ebook/9780691186832/differential-equations-on-fractals-pdf
- https://pi.math.cornell.edu/~fractals/5/courses.php (archived course orientation)
- https://personal.math.ubc.ca/~barlow/preprints/stfr.pdf
- https://pi.math.cornell.edu/~ektuley/mono2c.html (archived SG conventions)
- https://pi.math.cornell.edu/~mhall/conformallaplacian.pdf (Azzam–Hall–Strichartz)
- https://doi.org/10.1016/S0022-1236(02)00035-6 (Strichartz, intrinsic function spaces)

The build rejects duplicate IDs, missing prerequisites, dependency cycles, empty
lesson fields and any core dependency on an elective. Source lesson values are
our own study assessments, not copied exercises from those references.

## City-expansion validation

Thirteen progress regression tests cover old schemas and five-goal imports,
all core advances and prerequisites, chosen-city routes, early research access,
elective isolation, undo, focus and evidence round trips, unknown fields,
invalid input, quota failures and concurrent field preservation. Five exact
mathematical checks cover gasket vertex/edge counts, degree conventions,
harmonic extension and the 3/5 factor, finite resistances, an orthogonal
projection error, and reversible walk normalization.

Static checks verify all local links, all 177 graduate checklist IDs and all 75
city goal IDs, including the five retained task anchors. Browser QA uses a
separate local origin so it cannot alter the progress in the user's current
preview or on the live site. The finite numerical tests check representative
worked examples; they are not a verification of every theorem referenced in
the roadmap.

The city expansion was also exercised in the browser on desktop and at 390×844
in both themes: nested goal links, collapsed hints/solutions, chosen-city
recommendations and reload persistence, core advances, elective isolation,
search/no-results/filter navigation, and old-five-goal JSON round trips. The
fully completed 68-goal state shows 16/16 core cities and hides the completion
button while leaving elective work available. New routes have clean error logs.
Synthetic progress was removed on the isolated test port; the user's 8878
preview was opened without altering its stored progress.

Generated pages include content hashes in asset query strings so rebuilding
after a script/style change does not mix cached earlier code with new markup.
The phone header remains visible while reading, long formula text wraps, and
buttons stay within their city panels.

## Resource-first revision

The roadmap now uses subject names throughout. Internal `city-*` fragments,
CSS/data hooks, and the stored `focusCity` field are intentionally unchanged so
old links, JSON backups and progress continue to work. No metaphorical topic
names appear in the rendered page.

Each topic opens with its recommended book, lecture notes, videos or online
material, labelled access requirements, and a bounded reading sequence. Every
learning outcome maps to one of those assignments. Main texts are selected from
Hammack, Axler, Rutar, Doyle–Snell, Kigami, Strichartz, Baudoin and Barlow;
writing/research topics link author guidance and scoped papers. Partial notes,
archived course materials, research articles and full books are distinguished.
Checked source tables of contents rather than inventing exercise or page numbers.

Worked examples, proof tasks, hints, solutions and projects are retained in an
optional follow-up section. They contain no completion gates. Individual study
outcomes keep their exact IDs and notes. `markTopic` explicitly marks all study
outcomes for a selected topic, without touching other topics, legacy flags or
notes. Reopening a topic reverses only its outcome checks. No progress changes
merely from opening a resource.

Up next now recommends the topic and main resource. Core progress counts 16
studied topics, with the 68 retained learning outcomes shown separately so
earlier partial progress remains visible. Specializations stay outside core
completion; their individual options can be checked independently.

Sixteen progress tests now include topic-level completion, advancement through
the study plan without projects, and reopening while retaining notes. Static
checks require a scoped guide for all 17 topics, assignments for all 75 outcomes,
no completion controls inside optional projects, and no visible city terminology.
Rebuild with `python scripts/build_math_pages.py`.

## Graduate reference library

`render_graduate_library.py` organizes all 20 preserved catalogue nodes into ten subject collections and 30 expandable subsections. Edit its `AREAS` for concepts, scoped references, and exploration prompts. `graduate-library.css` and `graduate-library.js` provide the responsive collection cards and accent-insensitive multiword search. Search never changes progress. All 177 original checks, notes, resource anchors, projects, Lean levels, and stage IDs remain available. New open references are linked from their supporting subjects. No graduate topic gates the fractal roadmap.

## Shared reading resources and account sync

`render_reading_library.py` assembles stable resource identities and scoped assignments into one shelf on each math page. `study_guides.py` remains the authored source for assigned readings and includes the two physical Jay Cummings books as alternatives. `math-reading.js` saves page numbering, edition, section, notes and independent reading status in `readingResources`; these fields never complete outcomes. `math-account.js` connects the shared progress API to Supabase through the tested `math-sync-core.js` revision queue. See `supabase/README.md` for provisioning and live verification. Run `node --test scripts/test_math_sync.cjs scripts/test_math_progress.cjs`. No cloud project is configured by default.
