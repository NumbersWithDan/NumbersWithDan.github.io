# Statistics notebook maintenance

The public entry point is academics/statistics.html. There are 31 sequential
course modules and three reference pages under academics/statistics/.

## Single source of content

Edit academics/statistics/_content/*.html and catalog.json, then run:

    python scripts/build_stats_notes.py
    python scripts/verify_stats_notes.py

The builder preserves the site's theme and navigation and escapes HTML-sensitive
symbols inside TeX. The verifier requires NumPy and SciPy for independent
numerical/integral checks, in addition to its dependency-free structural checks.
Do not edit the generated pages directly.

## Review performed October 23, 2026

The first pass was checked against the locally supplied Wackerly, Mendenhall &
Scheaffer, *Mathematical Statistics with Applications*, seventh edition (939 PDF
pages). Printed textbook page p corresponds to PDF position p + 25.
Every course module has section references and both printed/PDF page locations.
The seven Stats I lectures, six Stats II lectures, four Stats II solution sets,
two Stats II exam prompts, and both comprehensive reviews informed coverage.
Image-only solution/exam PDFs were rendered for visual reading.

The review checked definitions, supports, parameter conventions, integrability,
independence requirements, exact versus asymptotic claims, likelihood support
indicators, score/global-maximization arguments, and confidence-pivot inversion.
The source map records concrete corrections. The supplied textbook's Theorem
10.2 was visually checked: its r0 - r degrees-of-freedom difference is reversed
under its own definitions; the notebook correctly uses r - r0.

The numerical verifier checks 60 values and identities, including integrals of
transformed densities and joint order-statistic densities, raw-data sample
variances, interval endpoints, p-values, error probabilities, c4 corrections,
quantile identities, and likelihood-ratio algebra. It also checks all local
links, anchors, math delimiters, and HTML tag integrity across 35 pages.
These checks complement mathematical review; they do not constitute a formal
proof of every statement or claim exhaustive coverage of the textbook.

## Printable edition

The PDF is built from the same fragments and catalog as the website, with every
solution expanded and module links rewritten into internal document destinations.
The output is academics/statistics/mathematical-statistics-notes.pdf.
Original lecture PDFs and textbook pages are not embedded.

Run the bundled PDF skill's artifact-operation marker before starting a new
PDF-authoring session. The current session already ran it. For reproduction:

1. Download the pinned MathJax 3.2.2 es5/tex-svg.js bundle from jsDelivr into
   tmp/stats-print/tex-svg.js. It stays local and ignored.
2. Run python scripts/print_stats_notes.py.
3. Set PLAYWRIGHT_MODULE to the installed Playwright package directory and
   CHROME_EXECUTABLE to the installed Chrome/Chromium executable, then run
   node scripts/render_stats_pdf.cjs.
4. Run scripts/paginate_stats_pdf.py using a Python environment with pypdf and
   reportlab. It adds the printed contents page numbers from the actual internal
   PDF destinations while preserving links and bookmarks.

The renderer waits for all math and fonts, requires 34 modules, checks MathJax
errors and internal links, and writes a tagged US Letter PDF with contents links,
bookmarks, page numbers, and embedded vector equations. It is an artifact render
job, separate from interactive browser QA.

Review the rendered PDF pages with Poppler after any content/layout change.
The copy saved in the user's course directory must match the final repository
PDF by SHA-256.

Temporary source extraction, render previews, and print HTML are ignored under
tmp/stats-sources/ and tmp/stats-print/. Do not commit course-source extracts.
