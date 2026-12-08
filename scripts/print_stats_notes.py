"""Assemble the exact website content into a book-shaped print document.

Run after build_stats_notes.py. The HTML is an intermediate; render it to PDF
with render_stats_pdf.cjs. No lecture PDFs or textbook text are embedded.
"""
from pathlib import Path
import html
import json
import re
from build_stats_notes import escape_math_html

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'academics/statistics/_content'
OUT = ROOT / 'tmp/stats-print'


def assemble():
    OUT.mkdir(parents=True, exist_ok=True)
    catalog = json.loads((SOURCE / 'catalog.json').read_text(encoding='utf-8'))
    modules = catalog['modules']
    known = {m['slug'] for m in modules}
    contents = []
    toc = []
    source_index = []
    for m in modules:
        slug = m['slug']
        fragment = escape_math_html((SOURCE / (slug + '.html')).read_text(encoding='utf-8'))
        # Global IDs and cross-module references remain unique in the combined book.
        fragment = re.sub(r'id="([^"]+)"', lambda v: f'id="{slug}-{v[1]}"', fragment)
        fragment = re.sub(r'href="#([^"]+)"', lambda v: f'href="#{slug}-{v[1]}"', fragment)

        def link(match):
            target, anchor = match[1], match[2]
            if target in known:
                return f'href="#{target}' + (f'-{anchor}' if anchor else '') + '"'
            return match[0]

        fragment = re.sub(r'href="([^"/]+)[.]html(?:#([^"]+))?"', link, fragment)
        fragment = fragment.replace('<details data-solution>', '<details data-solution open>')
        sources = ''.join(f'<li>{html.escape(s)}</li>' for s in m['sources'])
        contents.append(f'''<article class="book-module" id="{slug}">
<header><p class="eyebrow">{html.escape(m['part'])} · {html.escape(m['number'])}</p>
<h1>{html.escape(m['title'])}</h1><p class="lead">{html.escape(m['description'])}</p>
<p class="prereq"><strong>Bring with you:</strong> {html.escape(m['prerequisites'])}</p>
<p class="source-pointer"><a href="#source-{slug}">Further reading: textbook sections</a></p></header>
{fragment}
</article>''')
        source_index.append(f'<section id="source-{slug}"><h2>{html.escape(m["number"])} · {html.escape(m["title"])}</h2><ul>{sources}</ul></section>')
        toc.append(f'<li><a href="#{slug}"><span>{html.escape(m["number"])}</span> {html.escape(m["title"])}</a></li>')
    toc.append('<li><a href="#module-source-index"><span>Appendix</span> Textbook reading index</a></li>')

    document = r'''<!doctype html><html lang="en"><head><meta charset="utf-8">
<title>Mathematical Statistics — Study Notes</title>
<base href="__BASE__">
<style>
@font-face {font-family:Source;src:url("../../assets/fonts/source-sans-3-latin.woff2")}
@font-face {font-family:Fraunces;src:url("../../assets/fonts/fraunces-latin.woff2")}
@font-face {font-family:Mono;src:url("../../assets/fonts/jetbrains-mono-latin.woff2")}
@page {size:letter;margin:19mm 18mm 20mm}
* {box-sizing:border-box}
html {color:#152326;background:white}
body {font-family:Source,Arial,sans-serif;font-size:10.5pt;line-height:1.65;margin:0}
h1,h2,h3 {line-height:1.22;break-after:avoid;color:#173d3c}
h1,h2 {font-family:Fraunces,Georgia,serif;font-weight:600}
h1 {font-size:25pt;letter-spacing:-.025em;margin:0 0 12pt}
h2 {font-size:15pt;margin:23pt 0 11pt}
h3 {font-size:11.5pt;margin:16pt 0 8pt}
p {margin:0 0 11pt;orphans:3;widows:3}
.example p:has(> strong:first-child), details p:has(> strong:first-child) {break-after:avoid}
ul,ol {padding-left:18pt;margin:6pt 0 8pt}
li {margin-bottom:7pt;orphans:2;widows:2}
a {color:#155e63;text-decoration:none}
header {border-bottom:1pt solid #bdcbc6;padding-bottom:8pt;margin-bottom:11pt}
.cover {break-after:page;padding-top:90pt}
.cover h1 {font-size:40pt;line-height:1.12;margin:22pt 0}
.cover .subtitle {font-size:18pt;color:#45595a;line-height:1.45}
.cover .edition {margin-top:35pt;border-top:1pt solid #bcc9c5;padding-top:15pt}
.eyebrow {font:600 8.5pt Mono,monospace;letter-spacing:.05em;text-transform:uppercase;color:#246661}
.lead {font-size:12pt;color:#45595a}
.prereq {font-size:9pt;margin-top:12pt;color:#45595a}
.toc {break-after:page;line-height:1.4}
.toc ol {list-style:none;padding:0;columns:2;column-gap:20pt}
.toc li {margin:0;padding:5pt 20pt 5pt 0;border-bottom:.35pt solid #d4ddda;break-inside:avoid;font-size:9.5pt}
.toc span {display:inline;font-size:8pt;color:#526767;margin-right:5pt}
.book-module {break-before:page}
.result,.example,.pitfall,.intuition {border-left:2pt solid #4f7772;padding:12pt 13pt;margin:15pt 0;background:#f6f8f7}
.pitfall {border-left-color:#9d7333;background:#fbf9f3}
.result > :last-child,.example > :last-child,.pitfall > :last-child,.intuition > :last-child {margin-bottom:0}
.equation {margin:12pt 0;padding:4pt 0;break-inside:avoid}
mjx-container[display="true"] {margin:6pt 0 !important;max-width:100%}
mjx-container {font-size:94% !important}
details {border-top:.6pt solid #c5d1cd;border-bottom:.6pt solid #c5d1cd;padding:12pt 0;margin:14pt 0}
.worked-step {margin:14pt 0}
.worked-step > p:first-child {margin-bottom:6pt}
summary {font-weight:700;color:#235b56;list-style:none;break-after:avoid;margin-bottom:7pt}
details > p:last-child {margin-bottom:0}
pre {font:8pt/1.45 Mono,Consolas,monospace;white-space:pre-wrap;overflow-wrap:anywhere;background:#f2f5f3;padding:10pt;break-inside:avoid}
code {font-family:Mono,Consolas,monospace;font-size:.88em}
pre code {font-size:inherit}
.sources {font-size:8.4pt;color:#4c5d5d;border-top:.6pt solid #bccac5;margin-top:11pt;padding-top:6pt;break-inside:avoid}
.sources h2 {font-family:Source,Arial,sans-serif;font-size:10pt;margin:0 0 6pt}
.sources li {overflow-wrap:anywhere}
.sources p {font-size:8.4pt}
.source-pointer {font-size:8pt;color:#4c5d5d;margin-top:5pt}
.source-index {break-before:page;font-size:8.5pt;line-height:1.32}
.source-index section {break-inside:avoid}
.source-index h2 {font-family:Source,Arial,sans-serif;font-size:10.5pt;margin:10pt 0 5pt}
figure {margin:12pt 0;break-inside:avoid}
svg {max-width:100%;height:auto}
figcaption {font-size:9pt;color:#45595a}
</style>
<script>window.MathJax={tex:{inlineMath:[['\\(','\\)']],displayMath:[['\\[','\\]']]},svg:{fontCache:'local'},options:{skipHtmlTags:['script','noscript','style','textarea','pre','code']},startup:{ready(){MathJax.startup.defaultReady();MathJax.startup.promise.then(()=>{document.documentElement.dataset.mathReady='true'})}}};</script>
<script defer src="__MATHJAX__"></script>
</head><body>
<section class="cover"><p class="eyebrow">Numbers With Dan · Probability &amp; inference</p>
<h1>Mathematical<br>Statistics</h1><p class="subtitle">A graduate study notebook<br>Probability · distributions · inference</p>
<p class="edition">31 connected topics, a notation and R reference, and cumulative practice with complete solutions.</p>
<p>A guide to mathematical statistics, from probability foundations to statistical inference. Supporting reading: Wackerly, Mendenhall &amp; Scheaffer, <em>Mathematical Statistics with Applications</em>, seventh edition.</p>
<p>Study edition · December 2026</p>
<p>Use the contents links or PDF bookmarks to move between topics. Each module starts on a new page. All expandable website solutions are included in full. Textbook reading references appear in the index at the back.</p></section>
<section class="toc"><h1>Contents</h1><p>Read in sequence, or use a module’s prerequisite line to rebuild a missing connection. Formulas use lower-tail quantiles and shape–scale gamma notation consistently.</p><ol>__TOC__</ol></section>
__CONTENTS__
<article class="source-index" id="module-source-index"><h1>Textbook reading index</h1><p>Further explanations and exercises in Wackerly, Mendenhall &amp; Scheaffer, seventh edition. Page numbers refer to the printed book.</p>__SOURCE_INDEX__</article>
</body></html>'''
    document = document.replace('__BASE__', (ROOT / 'academics/statistics').as_uri() + '/')
    document = document.replace('__MATHJAX__', (OUT / 'tex-svg.js').as_uri())
    document = document.replace('__TOC__', ''.join(toc)).replace('__CONTENTS__', '\n'.join(contents))
    document = document.replace('__SOURCE_INDEX__', '\n'.join(source_index))
    out = OUT / 'mathematical-statistics-notes.html'
    out.write_text(document, encoding='utf-8')
    print(out)


if __name__ == '__main__':
    assemble()
