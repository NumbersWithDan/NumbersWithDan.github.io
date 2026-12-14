"""Check generated routes, catalogue preservation, IDs and local deep links."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import json
import re

ROOT = Path(__file__).resolve().parents[1]


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids, self.links, self.checks, self.goals = [], [], [], []
        self.text=[]
        self.project_depth=None
        self.details_depth=0
        self.project_checkboxes=[]
        self.guides=0
        self.feed(path.read_text(encoding='utf-8'))

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        if tag=='details':
            self.details_depth+=1
            if 'topic-projects' in d.get('class','').split(): self.project_depth=self.details_depth
        if 'topic-study-guide' in d.get('class','').split(): self.guides+=1
        if 'id' in d:
            self.ids.append(d['id'])
        for k in ('href', 'src'):
            if k in d:
                self.links.append(d[k])
        if 'data-legacy' in d:
            self.checks.append(d['data-legacy'])
        if 'data-goal' in d:
            self.goals.append(d['data-goal'])
            if self.project_depth is not None:self.project_checkboxes.append(d['data-goal'])

    def handle_endtag(self,tag):
        if tag=='details':
            if self.details_depth==self.project_depth:self.project_depth=None
            self.details_depth-=1

    def handle_data(self,data):
        self.text.append(data)


paths = [ROOT / 'fractal-roadmap/index.html', ROOT / 'academics/graduate-math.html']
pages = {p: Page(p) for p in paths}
for path, page in pages.items():
    assert len(page.ids) == len(set(page.ids)), f'Duplicate IDs: {path}'
    for link in page.links:
        url = urlsplit(link)
        if url.scheme or url.netloc:
            continue
        target = (ROOT / url.path.lstrip('/') if url.path.startswith('/') else path.parent / unquote(url.path)).resolve() if url.path else path
        if target.is_dir():
            target /= 'index.html'
        assert target.exists(), f'Missing local target {link} in {path}'
        if url.fragment and target.suffix == '.html':
            other = pages.get(target) or Page(target)
            assert unquote(url.fragment) in other.ids, f'Missing fragment {link} in {path}'
catalog = json.loads((ROOT / 'assets/data/math-study/legacy-catalog.json').read_text(encoding='utf-8'))
grad = pages[paths[1]]
expected = [m['id'] for item in catalog['nodes'] + catalog['projects'] + catalog['lean'] for m in item['milestones']]
assert set(expected) == set(grad.checks), 'A legacy milestone was dropped or renamed'
assert len(expected) == len(grad.checks), 'A legacy checkbox is duplicated'
for group in ('nodes', 'projects', 'lean', 'stages'):
    for item in catalog[group]:
        assert item['id'] in grad.ids, f'Missing original anchor {item["id"]}'
for resource in catalog['resources']:
    assert 'resource-' + resource['id'] in grad.ids
assert len(pages[paths[0]].ids) > 10
curriculum=json.loads((ROOT/'assets/data/math-study/fractal-curriculum.json').read_text(encoding='utf-8'))
fractal=pages[paths[0]]
goals=[g for c in curriculum['cities'] for g in c['goals']]
assert set(fractal.goals)=={g['id'] for g in goals}, 'Missing or renamed city goal checkbox'
assert len(fractal.goals)==len(goals), 'Duplicate city goal checkbox'
for city in curriculum['cities']:
    assert city['id'] in fractal.ids
for id in curriculum['legacyIds']:
    assert id in fractal.goals
assert fractal.guides==len(curriculum['cities']), 'Every topic needs a visible study guide'
assert not fractal.project_checkboxes, 'Optional projects must not contain completion gates'
assert not re.search(r'\b(city|cities|harbor|observatory|foundry|trailhead|crossroads|commons)\b',' '.join(fractal.text),re.I), 'Old topic metaphors remain visible'
for topic in curriculum['cities']:
    assert topic['study']['primary']['url'].startswith('https://')
    covered=[g for unit in topic['study']['units'] for g in unit['outcomes']]
    assert set(covered)=={g['id'] for g in topic['goals']}, 'Incomplete scoped reading plan'
print(f'Both routes: valid IDs and local links; {len(expected)} original milestones, {len(goals)} learning outcomes, and every catalogue anchor retained.')

# Shared reading identities must exist on both pages; assignments keep stable IDs.
from render_reading_library import collect
books=collect(curriculum,catalog)
assert len({b["id"] for b in books})==len(books)
for page in pages.values():
    for book in books:
        assert "reading-"+book["id"] in page.ids
    assert "account-login" in page.ids and "reading-search" in page.ids
assert {"cummings-proof","cummings-analysis","strichartz"} <= {b["id"] for b in books}
print(f"Shared reading shelf: {len(books)} unique resources, including both physical Cummings books.")
