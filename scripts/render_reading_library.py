"""Shared book shelf and scoped readings. Generated once, reused on both pages."""

import json

import hashlib

from html import escape as e



ALIASES={'hammack-proof':'proof','axler-ladr':'linear','axler-mira':'mira','mit-ocw-topology':'topology','falconer-fg':'falconer','strichartz-de':'strichartz','kigami-analysis':'kigami','mil':'lean','mit-complex-notes':'complex'}



def collect(data,catalog):

    books={}

    for topic in data['cities']:

        study=topic['study']

        for source in [study['primary'],*study['extras'],*[u['source'] for u in study['units']]]:

            books.setdefault(source['id'],dict(source,uses=[]))

        for u in study['units']:

            ident='reading-'+hashlib.sha256('|'.join(sorted(u['outcomes'])).encode()).hexdigest()[:12]

            books[u['source']['id']]['uses'].append(dict(id=ident,topic=topic['id'],title=topic['name'],scope=u['scope']))

    books['cummings-proof']['uses'].append(dict(id='cummings-proof-foundations',topic='city-trailhead',title='Proofs, Linear Algebra & Numerical Methods',scope='Your parallel proof-writing reference: choose direct proofs, sets, induction, logic, contrapositive, contradiction, functions or relations to match your current work in Book of Proof. These are alternatives, not additional required chapters.'))
    books['cummings-analysis']['uses'].append(dict(id='cummings-analysis-foundations',topic='city-trailhead',title='Undergraduate analysis foundations',scope='Use the sections on sequences, limits, continuity, and sequences of functions as needed. Record your edition and page numbers; chapter numbering may differ.'))
    books['cummings-analysis']['uses'].append(dict(id='cummings-analysis-topology',topic='city-topology',title='Metric Spaces & Topology',scope='The topology of the reals, continuity, and compactness supply concrete examples; use the topology reference for general metric and topological spaces.'))
    books['cummings-analysis']['uses'].append(dict(id='cummings-analysis-measure',topic='city-measure',title='Measure Theory & Integration',scope='Review real-analysis integration and convergence here when needed. This is supporting undergraduate material; Axler supplies the measure-theory extension.'))
    for r in catalog['resources']:

        key=ALIASES.get(r['id'],r['id'])

        books.setdefault(key,dict(id=key,title=r['name'],author=r.get('author',''),url=r['url'],kind=r['type'],access='Open/free resource' if r.get('free') else 'Book / library reference',uses=[]))

    for key,title,author,url in [

        ('judson-algebra','Abstract Algebra: Theory and Applications','Thomas W. Judson','https://judsonbooks.org/abstract-algebra-theory-and-applications/'),

        ('complex','18.112 Functions of a Complex Variable','Sigurdur Helgason · MIT OpenCourseWare','https://ocw.mit.edu/courses/18-112-functions-of-a-complex-variable-fall-2008/download/')]:

        books.setdefault(key,dict(id=key,title=title,author=author,url=url,kind='Online text / course',access='Free online material',uses=[]))

    return list(books.values())



def render(books):

    cards=[]

    for b in books:

        ident=b['id']

        units=''.join(f'<li><a href="../fractal-roadmap/#{u["topic"]}-study">{e(u["title"])}</a><p>{e(u["scope"])}</p><label>Reading status <select data-reading="{ident}" data-unit="{u["id"]}"><option value="not-started">Not started</option><option value="reading">Reading</option><option value="read">Read</option></select></label></li>' for u in b['uses'])

        cards.append(f'''<details class="reading-book" id="reading-{ident}" data-book="{ident}"><summary>{e(b['title'])}<span class="reading-location" data-location="{ident}"></span></summary><p>{e(b['author'])} · {e(b['kind'])}<br>{e(b['access'])}</p><a class="button alt" data-resume="{ident}" href="{e(b['url'])}" target="_blank" rel="noopener noreferrer">Open resource / companion site ↗</a><div class="reading-fields"><label>Reading status<select data-book-field="status" data-book-id="{ident}"><option value="not-started">Not started</option><option value="reading">Reading</option><option value="read">Read</option></select></label><label>Page number<input type="number" min="1" step="1" inputmode="numeric" data-book-field="page" data-book-id="{ident}"></label><label>Page numbering<select data-book-field="pageKind" data-book-id="{ident}"><option value="printed">Printed book / printed page</option><option value="pdf">PDF viewer page</option></select></label><label>Edition / copy<input type="text" data-book-field="edition" data-book-id="{ident}" placeholder="e.g. 2nd edition, physical copy"></label><label>Chapter, section or timestamp<input type="text" data-book-field="section" data-book-id="{ident}" placeholder="e.g. Chapter 3, §2.1 or 18:40"></label></div><label>Reading notes<textarea rows="3" data-book-field="notes" data-book-id="{ident}" placeholder="Where to resume, exercises, or questions…"></textarea></label>{'<details><summary>Assigned sections & connected topics</summary><ul class="reading-units">'+units+'</ul></details>' if units else ''}</details>''')

    return '<section class="study-card reading-library" id="reading-library"><div class="section-label">Your shared reading library</div><h2>Books, notes & reading positions</h2><p>One saved place per resource, shared across both math pages. Track printed pages separately from PDF viewer pages. Marking reading as read never completes a topic or project.</p><p><a href="#reading-cummings-proof">Your Proofs book</a> · <a href="#reading-cummings-analysis">Your Real Analysis book</a> · <a href="#reading-strichartz">Strichartz: all assigned sections</a></p><label>Find a resource<input type="search" id="reading-search" placeholder="Title or author"></label><p id="reading-results" role="status"></p>'+''.join(cards)+'</section>'

