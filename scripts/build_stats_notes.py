"""Build the static statistics notebook. Run with Python 3; no dependencies.

Edit academics/statistics/_content/*.html and catalog.json, then rerun this file.
Course PDFs stay outside the repository; references use filenames and PDF page numbers.
"""
from pathlib import Path
import html
import json
import re

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / 'academics/statistics'
SOURCE = DEST / '_content'


def escape_math_html(fragment):
    """Keep inequalities and alignment ampersands as math text, never HTML tags."""
    return re.sub(r'\\\(.*?\\\)|\\\[.*?\\\]',
                  lambda m: html.escape(html.unescape(m[0]), quote=False),
                  fragment, flags=re.S)


def page(title, description, body, home=False):
    prefix = '../' if home else '../../'
    academics = '' if home else '../'
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} | Statistics | Numbers With Dan</title>
<meta name="description" content="{html.escape(description, quote=True)}">
<link rel="stylesheet" href="{prefix}assets/css/main.css">
<link rel="stylesheet" href="{prefix}assets/css/theme.css">
<link rel="stylesheet" href="{prefix}assets/css/stats-notes.css">
<script src="{prefix}assets/js/theme.js"></script>
<script>window.MathJax={{tex:{{inlineMath:[['\\\\(','\\\\)']],displayMath:[['\\\\[','\\\\]']]}},options:{{skipHtmlTags:['script','noscript','style','textarea','pre','code']}}}};</script>
<script defer src="https://cdn.jsdelivr.net/npm/mathjax@3.2.2/es5/tex-chtml.js"></script>
<script defer src="{prefix}assets/js/stats-notes.js"></script>
</head>
<body class="is-preload stats-notebook">
<a class="stats-skip" href="#notes-main">Skip to notes</a>
<div id="page-wrapper">
<header id="header"><div class="logo container"><div><h1><a id="logo" href="{prefix}index.html">Numbers With Dan</a></h1><p>Mathematical Statistics</p></div></div></header>
<nav id="nav" aria-label="Main navigation"><ul>
<li><a href="{prefix}index.html">Home</a></li><li><a href="{prefix}data/index.html">Data</a></li>
<li class="current"><a href="{academics}index.html">Academics</a><ul>
<li><a href="{academics}numerical-analysis/index.html">Numerical Analysis</a></li>
<li><a href="{academics}real-analysis.html">Real Analysis</a></li>
<li><a href="{academics}statistics.html">Statistics</a></li>
<li><a href="{academics}deep-learning/index.html">Deep Learning</a></li></ul></li>
<li><a href="{prefix}sports/index.html">Sports</a></li><li><a href="{prefix}about/index.html">About</a></li>
</ul></nav>
<main id="notes-main" class="stats-shell">{body}</main>
<footer class="stats-footer"><p><a href="{academics}statistics.html">Statistics notebook</a> · <a href="{academics}index.html">All academics</a> · Numbers With Dan</p><p>Site design adapted from <a href="https://html5up.net">HTML5 UP</a>.</p></footer>
</div>
<script src="{prefix}assets/js/jquery.min.js"></script>
<script src="{prefix}assets/js/jquery.dropotron.min.js"></script>
<script src="{prefix}assets/js/jquery.scrolly.min.js"></script>
<script src="{prefix}assets/js/browser.min.js"></script>
<script src="{prefix}assets/js/breakpoints.min.js"></script>
<script src="{prefix}assets/js/util.js"></script>
<script src="{prefix}assets/js/main.js"></script>
</body></html>'''


def build():
    catalog = json.loads((SOURCE / 'catalog.json').read_text(encoding='utf-8'))
    modules = catalog['modules']
    for i, m in enumerate(modules):
        content = escape_math_html((SOURCE / (m['slug'] + '.html')).read_text(encoding='utf-8'))
        headings = re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', content)
        toc = ''.join(f'<li><a href="#{anchor}">{re.sub(r"^[0-9]+[.] ", "", label)}</a></li>' for anchor, label in headings)
        sources = ''.join(f'<li>{html.escape(s)}</li>' for s in m['sources'])
        sequence = ''
        for label, j in [('Previous', i - 1), ('Next', i + 1)]:
            if 0 <= j < len(modules):
                other = modules[j]
                sequence += f'<a href="{other["slug"]}.html"><span>{label}</span>{html.escape(other["title"])}</a>'
        course = m['course']
        sidebar = f'''<aside class="stats-sidebar"><details class="stats-navigation" open><summary>Contents &amp; study tools</summary><a href="../statistics.html">← Course contents</a>
<p class="stats-eyebrow">On this page</p><ol>{toc}<li><a href="#sources">Source trail</a></li></ol>
<div class="stats-tools"><button type="button" data-toggle-solutions>Show all solutions</button><button type="button" data-print>Print this module</button></div>
<a href="reference.html">Notation &amp; R reference</a><a href="review.html">Cumulative practice</a></details></aside>'''
        body = f'''<nav class="stats-breadcrumb" aria-label="Breadcrumb"><a href="../statistics.html">Statistics</a><span aria-hidden="true"> / </span><span>{html.escape(course)}</span></nav>
<div class="stats-layout">{sidebar}<article class="stats-article" data-module="{m['slug']}">
<header class="stats-title"><p class="stats-eyebrow">{html.escape(course)} · {html.escape(m['number'])}</p>
<h1>{html.escape(m['title'])}</h1><p class="stats-lead">{html.escape(m['description'])}</p>
<p class="stats-prereq"><strong>Bring with you:</strong> {html.escape(m['prerequisites'])}</p></header>
{content}
<section id="sources" class="stats-sources"><h2>Source trail</h2><p>Rewritten study notes following Dr. Nahid Hasan’s MATH 501/502 materials and the course’s Wackerly, Mendenhall &amp; Scheaffer textbook sequence. Page references below are <strong>PDF page positions</strong>, including title pages, rather than printed slide numbers. Examples are reworked and notation is standardized.</p><ul>{sources}</ul><p><a href="sources.html">Full coverage map and corrections</a></p></section>
<label class="stats-complete"><input type="checkbox" data-complete> Mark this module reviewed on this device</label>
<nav class="stats-sequence" aria-label="Module sequence">{sequence}</nav></article></div>'''
        (DEST / (m['slug'] + '.html')).write_text(page(m['title'], m['description'], body), encoding='utf-8')

    cards = ''
    for course, label in [('Stats I', 'Probability, distributions & dependence'), ('Stats II', 'Sampling, estimation & testing'), ('Reference', 'Keep within reach')]:
        group = [m for m in modules if m['course'] == course]
        cards += f'<section class="stats-course" id="{course.lower().replace(" ", "-")}"><header><p class="stats-eyebrow">{course}</p><h2>{label}</h2></header><div class="stats-cards">'
        for m in group:
            search = html.escape(' '.join([m['title'], m['description'], m.get('keywords', ''), course]), quote=True)
            cards += f'''<article class="stats-card" data-search="{search}" data-card="{m['slug']}"><p class="stats-eyebrow">{html.escape(m['number'])}<span class="stats-reviewed" hidden> · Reviewed</span></p><h3><a href="statistics/{m['slug']}.html">{html.escape(m['title'])}</a></h3><p>{html.escape(m['description'])}</p></article>'''
        cards += '</div></section>'
    intro = (SOURCE / 'introduction.html').read_text(encoding='utf-8')
    body = f'''<article class="stats-index"><header class="stats-title"><p class="stats-eyebrow">MATH 501 &amp; 502 · Graduate study notebook</p><h1>Mathematical Statistics</h1><p class="stats-lead">Build the intuition. Follow the mathematics. Come back when you need the details.</p><p>Two courses, organized into {len([m for m in modules if m['course'] != 'Reference'])} focused modules, plus a notation guide, practice collection, and source map.</p></header>{intro}
<section class="stats-find" aria-label="Find notes"><label for="stats-search">Find a topic</label><input type="search" id="stats-search" placeholder="Try Bayes, gamma, sufficiency, confidence interval…" autocomplete="off"><p id="stats-search-status" role="status" aria-live="polite">Browse the course sequence below.</p><p id="stats-progress"></p><a id="stats-resume" hidden>Continue your last module →</a></section>
{cards}<p id="stats-empty" hidden>No modules match. Try a broader term or clear the search.</p></article>'''
    (ROOT / 'academics/statistics.html').write_text(page('Course notes', 'Graduate mathematical statistics notes for MATH 501 and MATH 502: probability, inference, worked derivations, and practice.', body, True), encoding='utf-8')
    print(f'Built statistics index and {len(modules)} pages.')


if __name__ == '__main__':
    build()
