"""Build the two static math pages. Python standard library only; no Next build needed.

Run from any directory: python scripts/build_math_pages.py
Edit scripts/math-study/roadmap.html for lessons, legacy-catalog.json for preserved
catalogue entries, and this file for page structure and graduate introductions.
"""
from pathlib import Path
from html import escape
import json
import hashlib
from build_fractal_curriculum import write_data
from render_fractal_topics import render as render_topics
from render_graduate_library import render as render_library
from render_reading_library import collect as collect_readings, render as render_readings, ALIASES as RESOURCE_ALIASES

ROOT = Path(__file__).resolve().parents[1]
CATALOG = json.loads((ROOT / 'assets/data/math-study/legacy-catalog.json').read_text(encoding='utf-8'))
RESOURCES = {r['id']: r for r in CATALOG['resources']}


def e(value):
    return escape(str(value), quote=True)


def checks(item):
    return ''.join(f'<label class="completion"><input type="checkbox" data-legacy="{e(m["id"])}"> {e(m["label"])}</label>' for m in item['milestones'])


def resource_links(item):
    return '<ul class="resource-list">' + ''.join(
        f'<li><a href="#resource-{e(r["id"])}">{e(RESOURCES[r["id"]]["name"])}</a>'
        f'<span class="resource-meta">{e(r.get("note", "Optional supporting reference"))}</span></li>'
        for r in item.get('resources', []) if r['id'] in RESOURCES) + '</ul>'


AREA_INTROS = {
    'complex-analysis': (
        'Complex analysis', 'Holomorphic functions, Cauchy theory, conformal maps, normal families, and an introduction to Julia sets.',
        'Complex dynamics connects iteration to geometric structure. Planar IFS only needs complex arithmetic at first; holomorphic theory becomes useful if you pursue Julia sets.',
        'Write z ↦ az+b as a real 2×2 matrix and draw the image of a triangle. Then read the opening holomorphic-function section of Stein & Shakarchi.', 'stein-complex', 'fractal-ifs-separation', 'Self-Similarity & Fractal Dimension · IFS'),
    'abstract-algebra': (
        'Abstract algebra', 'Groups and actions, rings, fields, quotient constructions, and symmetry.',
        'Group actions describe symmetries and word compositions in an IFS. Learn the algebra you need when a construction uses it.',
        'Compute the rotations and reflections of an equilateral triangle, build its composition table, and distinguish a group of symmetries from a semigroup of contractions.', 'hammack-proof', 'fractal-ifs-separation', 'Self-Similarity & Fractal Dimension · composing maps'),
    'topology': (
        'Topology', 'Open and closed sets, metric spaces, continuity, compactness, connectedness, products, and quotients.',
        'Compact attractors and separation conditions become clearer in metric language. You can learn compactness for one construction before studying general topology.',
        'Use the open-cover definition of compactness to prove that a continuous image of a compact set is compact. Consult Munkres or the archived MIT notes only where needed.', 'mit-ocw-topology', 'fractal-ifs-separation', 'Topology & IFS connections'),
    'real-analysis': (
        'Real analysis & measure theory', 'Metric convergence, uniform convergence, outer measures, integration, convergence theorems, and Hausdorff measure.',
        'Covering estimates and measures provide the language for rigorous dimension arguments and later mass-distribution bounds.',
        'Review infima and countable sums, then work the countable-cover exercise in Self-Similarity & Fractal Dimension. Use Axler’s open text for outer measures when needed.', 'axler-mira', 'fractal-endpoint-covers', 'Self-Similarity & Fractal Dimension · Hausdorff covers'),
    'dynamical-systems': (
        'Dynamical systems', 'Logistic iteration, fixed points, bifurcations, Lyapunov exponents, symbolic coding, and invariant sets.',
        'Iteration links Python experiments to attractors and fractal geometry; symbolic coding supplies another description of self-similar sets.',
        'Iterate x ↦ rx(1−x) at r = 2.8 and 3.2. Plot trajectories, discard a stated transient, and compare the long-run behavior with fixed-point stability.', 'strogatz-ndc', 'fractal-question-plan', 'Reading Papers & Reproducing Results · questions'),
}


def topic_details(node, inline=False):
    ident = '' if inline else f' id="{e(node["id"])}"'
    return f'''<details class="catalog-item"{ident}>
<summary>{e(node['name'])} · preserved checklist <span class="legacy-progress" data-legacy-count="{e(node['id'])}"></span></summary>
<p>{e(node['description'])}</p><p><strong>Topics:</strong> {e('; '.join(node['topics']))}</p>
{resource_links(node)}{checks(node)}
<label class="note-label">Existing topic notes<textarea data-legacy-note="{e(node['id'])}" rows="3"></textarea></label>
</details>'''


def graduate():
    cards = []
    used = set()
    for ident, (title, study, why, entry, resource, step, step_label) in AREA_INTROS.items():
        nodes = [n for n in CATALOG['nodes'] if n['id'] in ([ident, 'measure-theory'] if ident == 'real-analysis' else [ident])]
        used.update(n['id'] for n in nodes)
        detail = ''.join(topic_details(n, inline=n['id'] == ident) for n in nodes)
        # The algebra entry is our concrete exercise; Book of Proof is just a proof refresher.
        entry_link = 'Proof refresher' if ident == 'abstract-algebra' else 'Supporting resource'
        cards.append(f'''<section class="study-card area-card" id="{ident}"><h2>{title}</h2>
<p>{study}</p><p><strong>Why it matters:</strong> {why}</p>
<div class="entry"><strong>One entry point</strong><p>{entry}</p><a href="#resource-{resource}">{entry_link}</a></div>
<p><a href="../fractal-roadmap/#{step}">{step_label}</a></p>{detail}</section>''')
    other = ''.join(topic_details(n) for n in CATALOG['nodes'] if n['id'] not in used)
    projects = ''.join(f'''<details class="catalog-item" id="{e(p['id'])}"><summary>{e(p['name'])}<span class="legacy-progress" data-legacy-count="{e(p['id'])}"></span></summary><p>{e(p['description'])}</p><p><strong>Tools:</strong> {e(', '.join(p['stack']))}</p><p>{e(p.get('deliverable', 'A rerunnable notebook with interpretation and limitations.'))}</p>{checks(p)}<label class="note-label">Existing project notes<textarea data-project-note="{e(p['id'])}" rows="3"></textarea></label></details>''' for p in CATALOG['projects'])
    lean = ''.join(f'''<details class="catalog-item" id="{e(p['id'])}"><summary>Level {p['level']} · {e(p['name'])}<span class="legacy-progress" data-legacy-count="{e(p['id'])}"></span></summary><p>{e(p['description'])}</p>{resource_links(p)}{checks(p)}</details>''' for p in CATALOG['lean'])
    resources = ''.join(f'''<li id="resource-{e(r['id'])}"><a href="{e(r['url'])}">{e(r['name'])}</a> — {e(r.get('author',''))}<span class="resource-meta">{e(r['subject'])} · {e(r['type'])} · {'Open/free resource' if r.get('free') else 'Book / reference'}. {e(r.get('notes',''))}</span></li>''' for r in CATALOG['resources'])
    stages = ''.join(f'<li id="{e(s["id"])}"><strong>{e(s["name"])}</strong>: ' + ' · '.join(f'<a href="#{e(n)}">{e(next(x["name"] for x in CATALOG["nodes"] if x["id"] == n))}</a>' for n in s['nodeIds']) + '</li>' for s in CATALOG['stages'])
    return f'''<section class="study-card"><h2>Browse broadly. Study selectively.</h2><p>This is a reference, not a gate. Every checklist here is optional for the <a href="../fractal-roadmap/">Fractal Research Roadmap</a>. Pick an idea when a proof, computation, or question needs it.</p><p>Your existing checkmarks and topic/project notes appear below. The original full workspace remains available for its paper library, journal, research ideas, weekly planning, and Lean backlog.</p><a href="../fractal-roadmap/legacy.html">Open original full workspace</a></section>
<nav aria-label="Browse graduate math"><ul class="browse-links"><li><a href="#complex-analysis">Complex analysis</a></li><li><a href="#abstract-algebra">Algebra</a></li><li><a href="#topology">Topology</a></li><li><a href="#real-analysis">Analysis & measure</a></li><li><a href="#dynamical-systems">Dynamics</a></li><li><a href="#projects">Projects</a></li><li><a href="#lean">Lean</a></li><li><a href="#opportunities">Opportunities</a></li></ul></nav>
<div class="area-grid">{''.join(cards)}</div>
<section class="study-card catalog-group" id="opportunities"><div class="section-label">Explore, without choosing a specialty</div><h2>Opportunities & research prompts</h2>
<p class="muted">Sources checked December 4, 2026. These are reading and project leads, not advertised vacancies or open applications.</p>
<article class="catalog-item"><h3>A small paper reproduction</h3><p><a href="https://arxiv.org/abs/2606.05565v1">On the revolving structure of the Lévy dragon and its linear transforms</a> — preprint submitted June 4, 2026. Try its opening finite construction before the later graph machinery. <a href="../fractal-roadmap/#fractal-reproduce-result">Use the bounded target in Reading Papers & Reproducing Results</a>.</p></article>
<article class="catalog-item"><h3>Find a paper near your experiment</h3><p>The <a href="https://arxiv.org/list/math.DS/recent">arXiv Dynamical Systems feed</a> is a live discovery source. Skim abstracts for one tractable figure or lemma; record the version and check cited prerequisites. <a href="../fractal-roadmap/#fractal-question-plan">Use Reading Papers & Reproducing Results’s literature log</a>.</p></article>
<article class="catalog-item"><h3>Browse seminar themes</h3><p><a href="https://www.maths.ox.ac.uk/groups/geometry/titles-and-abstracts">Oxford’s geometry seminar directory</a> links geometry, analysis, and topology series. Its page was last updated June 3, 2025; treat it as a directory only. Check an individual organizer’s page for current dates, attendance rules, and remote access before making plans. No event here is presented as upcoming.</p></article>
<article class="catalog-item"><h3>A project you can start yourself</h3><p>Use the existing <a href="#proj-dimension-lab">Dimension Lab</a> to compare finite-sampling bias across Cantor and Sierpiński examples. Or explore a small formalization in <a href="#lean-4">Lean Level 4</a>. These are self-directed prompts with no deadline or enrollment requirement.</p></article></section>
<section class="study-card catalog-group" id="projects"><h2>Projects & computational labs</h2><p>Original project IDs and progress are retained. Choose only what supports your current question.</p>{projects}</section>
<section class="study-card catalog-group" id="lean"><h2>Optional Lean exercises</h2><p>Formalization is a parallel tool. None of these levels changes the next required fractal task.</p>{lean}</section>
<section class="study-card catalog-group" id="adjacent-topics"><h2>More of the original map</h2><p>Proof refreshers, fractal references, probability, functional analysis, and later research directions remain available without prerequisite locks.</p>{other}</section>
<section class="study-card catalog-group" id="resources"><h2>Resource shelf</h2><p>The original 29 resources are reused here. Publisher links and older course archives are reference material; availability and editions may change.</p><ul class="resource-list">{resources}</ul></section>
<details class="study-card" id="legacy-stages"><summary>Original stage index · reference only</summary><p>The old stages are preserved as an index, not a required study order.</p><ul>{stages}</ul></details>'''


ACCOUNT = '''<section class="study-card account-panel" aria-labelledby="account-heading"><h2 id="account-heading">Your study account</h2><p id="account-status" role="status" aria-live="polite">Progress is saved in this browser.</p><div class="study-actions"><button type="button" id="account-login">Sign in with GitHub</button><button type="button" id="account-logout" hidden>Sign out</button><button type="button" id="account-sync" hidden>Sync now</button></div><div id="account-migration" hidden><p>Your account and this browser’s guest progress are separate. Add the existing guest progress to your account? Conflicting edits will be shown for review.</p><button type="button" id="account-adopt">Add this browser’s progress</button><button type="button" id="account-skip">Keep account progress only</button></div><div id="account-conflicts" aria-live="polite"></div></section>'''

TOOLS = '''<section class="study-card" aria-labelledby="progress-heading"><h2 id="progress-heading">Your progress</h2><p>Saved in this browser on this address. Existing tracker entries stay intact; core topic completion follows your saved learning outcomes.</p><div class="study-tools"><button class="button alt" id="export-progress" type="button">Export JSON</button><label class="button alt" for="import-file">Import JSON file</label><input type="file" id="import-file" accept="application/json,.json"><details><summary>View or paste JSON backup</summary><p>Imports merge with existing progress. Existing notes take priority on conflicts; full local and imported snapshots are kept in the exported backup.</p><label for="progress-json">Progress JSON</label><textarea id="progress-json" spellcheck="false"></textarea><button class="button alt" id="show-json" type="button">Show current JSON</button> <button class="button alt" id="import-json" type="button">Merge pasted JSON</button></details></div><p id="progress-status" class="study-status" role="status" aria-live="polite"></p></section>'''


def page(title, subtitle, body, kind):
    graduate_page = kind == 'graduate'
    for resource in CATALOG['resources']:
        resource_id=RESOURCE_ALIASES.get(resource['id'],resource['id'])
        body=body.replace('href="'+e(resource['url'])+'"','href="#reading-'+resource_id+'"')
    body=body.replace('href="https://richardhammack.github.io/BookOfProof/"','href="#reading-proof"')
    for resource in READING_BOOKS:
        body=body.replace('href="'+e(resource['url'])+'"','href="#reading-'+resource['id']+'"')
    def asset(path):
        digest = hashlib.sha256((ROOT / path).read_bytes()).hexdigest()[:10]
        return '../' + path + '?v=' + digest
    styles = ['assets/css/main.css','assets/css/theme.css','assets/css/math-study.css','assets/css/math-account.css']
    if not graduate_page:
        styles.append('assets/css/fractal-atlas.css')
    else:
        styles.append('assets/css/graduate-library.css')
    head_assets = ''.join(f'<link rel="stylesheet" href="{asset(path)}">' for path in styles)
    head_assets += f'<script src="{asset("assets/js/theme.js")}"></script>'
    head_assets += ''.join(f'<script src="{asset(path)}" defer></script>' for path in ['assets/js/fractal-curriculum.js','assets/js/reading-catalog.js','assets/js/math-progress.js','assets/js/math-study.js','assets/js/math-reading.js','assets/js/math-sync-core.js','assets/js/supabase-config.js','assets/js/math-account.js'])
    if graduate_page:
        head_assets += f'<script src="{asset("assets/js/graduate-library.js")}" defer></script>'
    return f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="description" content="{e(subtitle)}"><title>{e(title)} · Numbers With Dan</title>
<link rel="icon" href="../fractal-roadmap/favicon.ico">{head_assets}</head>
<body class="study-page{' fractal-atlas' if not graduate_page else ''}" data-study-page="{kind}"><a class="skip-link" href="#study-main">Skip to study content</a><nav id="nav" aria-label="Main navigation"><ul><li><a href="../academics/index.html">Academics</a></li><li{' class="current"' if not graduate_page else ''}><a href="../fractal-roadmap/"{' aria-current="page"' if not graduate_page else ''}>Fractal roadmap</a></li><li{' class="current"' if graduate_page else ''}><a href="../academics/graduate-math.html"{' aria-current="page"' if graduate_page else ''}>Graduate math</a></li></ul></nav>
<main id="study-main" class="study-shell"><header class="study-heading"><div class="section-label">{'The study path' if not graduate_page else 'The reference shelf'} · Mathematics</div><h1>{e(title)}</h1><p>{e(subtitle)}</p></header>
{ACCOUNT}
{body}
{READING_SHELF}
{TOOLS}<noscript><p>Study content is available without JavaScript. Enable JavaScript for progress, Up next updates, and JSON import/export.</p></noscript>
<footer class="study-footer"><a href="../index.html">Numbers With Dan</a><a href="../fractal-roadmap/">Fractal Research Roadmap</a><a href="../academics/graduate-math.html">Graduate Math & Opportunities</a></footer></main></body></html>
'''


def main():
    global READING_SHELF, READING_BOOKS
    data = write_data()
    books=collect_readings(data,CATALOG)
    READING_BOOKS=books
    (ROOT/'assets/js/reading-catalog.js').write_text('window.MathReadingCatalog = '+json.dumps(books,ensure_ascii=False)+';\n',encoding='utf-8')
    READING_SHELF=render_readings(books)
    lessons = render_topics(data)
    (ROOT / 'fractal-roadmap/index.html').write_text(page('Fractal Research Roadmap', 'A connected journey from undergraduate foundations to research in analysis on fractals.', lessons, 'fractal'), encoding='utf-8')
    (ROOT / 'academics/graduate-math.html').write_text(page('Graduate Math & Opportunities', 'Explore pure math, useful resources, and research directions at your own pace.', render_library(CATALOG, topic_details, graduate()), 'graduate'), encoding='utf-8')
    print('Built /fractal-roadmap/ and /academics/graduate-math.html')


if __name__ == '__main__':
    main()
