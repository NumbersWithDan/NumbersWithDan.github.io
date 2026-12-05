"""Render resource-first topic guides, retaining old progress and fragment IDs."""
from html import escape
from pathlib import Path
import re

ROOT=Path(__file__).resolve().parents[1]


def e(value):
    return escape(str(value),quote=True)


def resource_link(resource, label=None, css=''):
    css_attr=f' class="{e(css)}"' if css else ''
    return f'<a href="{e(resource["url"])}" target="_blank" rel="noopener noreferrer"{css_attr}>{e(label or resource["title"])}</a>'


def resource_meta(resource):
    return f'<p class="resource-access">{e(resource["author"])} · {e(resource["kind"])}<br>{e(resource["access"])}</p>'


def legacy_projects():
    source=(ROOT/'scripts/math-study/roadmap.html').read_text(encoding='utf-8')
    chunks=re.split(r'<details class="study-card lesson" id="([^"]+)">',source)
    result={}
    for i in range(1,len(chunks),2):
        ident,chunk=chunks[i:i+2]
        body=chunk.split('<div class="lesson-body">',1)[1].split('\n  </div>\n</details>',1)[0]
        body=re.sub(r'<label class="completion">.*?</label>','',body,flags=re.S)
        body=re.sub(r'<label class="note-label">.*?</label>','',body,flags=re.S)
        body=body.replace('Done when:','Project self-check:')
        body=body.replace('steps 1–4','the earlier geometry examples').replace('step 3’s Optional panel','the IFS example’s Optional panel')
        body=body.replace('step 4','the reproduction example').replace('step 5’s','the research-plan example’s').replace('step 2','the endpoint example').replace('step 3','the IFS example')
        result[ident]='\n'.join(line.rstrip() for line in body.splitlines())
    assert len(result)==5
    return result


def render(data):
    topics={t['id']:t for t in data['cities']}
    goals={g['id']:g for t in topics.values() for g in t['goals']}
    first=topics[goals[data['required'][0]]['cityId']]
    study=first['study']
    primary=study['primary']
    core_topics=sum(not t['optional'] for t in topics.values())
    old=legacy_projects()
    parts=[f'''<div class="atlas-opening">
<section id="up-next" class="study-card next-card" aria-labelledby="next-heading">
<div class="section-label">Up next <span id="path-count">0 / {core_topics} core topics studied</span></div>
<p id="next-city" class="next-city">Recommended self-study</p><h2 id="next-heading">{e(first['name'])}</h2>
<p id="next-task">{e(study['overview'])}</p>
<div class="next-reading"><span class="section-label">Start here</span><a id="next-resource-title" href="{e(primary['url'])}" target="_blank" rel="noopener noreferrer">{e(primary['title'])}</a><p id="next-resource-meta" class="resource-access">{e(primary['kind'])} · {e(primary['access'])}</p></div>
<p id="next-effort" class="effort">Self-paced · follow the scoped reading guide</p>
<div class="done-when"><strong>When to mark it studied</strong><p id="next-criterion">You have worked through the listed reading, can explain its main ideas, and have recorded any gaps to revisit. Projects and extra material are optional.</p></div>
<p id="next-connection" class="muted"></p>
<div class="study-actions"><a id="next-link" class="button" href="#{first['id']}-study">View study guide</a><button id="next-done" type="button" class="button alt">Mark topic studied & continue</button></div>
<progress id="path-progress" value="0" max="{core_topics}" aria-label="Core topics studied"></progress><p id="outcome-count" class="muted">0 / {len(data['required'])} learning outcomes covered</p>
<p id="completion-announcement" class="muted" role="status" aria-live="polite"></p></section>
<aside class="study-card atlas-guide"><div class="section-label">Your self-study companion</div><h2>Choose a topic.<br>Learn from a source.</h2>
<ol class="study-workflow"><li><strong>Study</strong> the recommended textbook, notes or lectures, using the suggested scope.</li><li><strong>Explore</strong> a project, worked example or extra resource afterward if useful.</li><li><strong>Mark studied</strong> and continue. You can revisit or reopen any topic.</li></ol>
<div class="atlas-stats"><span><strong>{len(topics)}</strong> topics</span><span><strong>{core_topics}</strong> core topics</span><span><strong>7</strong> specialty options</span></div>
<p>This page organizes your learning; the linked resources provide the course. Existing progress and notes are retained.</p><a href="#city-map-heading">Browse topics</a> · <a href="#route-guide">How to use the roadmap</a></aside></div>
<section class="study-card atlas-section" aria-labelledby="city-map-heading"><div class="atlas-section-heading"><div><div class="section-label">The learning roadmap</div><h2 id="city-map-heading">Topics and their connections</h2></div><p id="cities-count" class="muted">0 / {core_topics} core topics studied</p></div>
<p class="muted">Open a topic for its main resource, reading scope, alternatives and optional projects. Connections suggest useful background; they do not lock a topic.</p>
<div class="map-legend"><span class="legend-dot ready">Ready to study</span><span class="legend-dot active">In progress</span><span class="legend-dot complete">Studied</span><span class="legend-dot elective">Specialization</span></div>
<div class="city-map" aria-label="Topic connections"><svg class="city-roads" viewBox="0 0 1000 760" preserveAspectRatio="none" aria-hidden="true">''']
    seen=set()
    for topic in topics.values():
        for target in topic['connections']:
            key=tuple(sorted([topic['id'],target]))
            if key in seen: continue
            seen.add(key)
            other=topics[target]
            x1,y1,x2,y2=topic['x']*10,topic['y']*7.6,other['x']*10,other['y']*7.6
            parts.append(f'<path class="{"elective-road" if topic["optional"] or other["optional"] else ""}" d="M{x1},{y1} C{x1},{(y1+y2)/2} {x2},{(y1+y2)/2} {x2},{y2}"/>')
    parts.append('</svg>')
    for t in topics.values():
        parts.append(f'''<a href="#{t['id']}" class="map-city {'elective-city' if t['optional'] else ''}" data-map-city="{t['id']}" style="--map-x:{t['x']}%;--map-y:{t['y']}%"><span class="map-city-number">{t['number']:02}</span><span class="map-city-name">{e(t['name'])}</span><span class="map-city-progress" data-city-count="{t['id']}">0 / {len(t['goals'])} outcomes</span></a>''')
    parts.append('''</div><p class="map-caption">Study connected topics in parallel when helpful. Select a current topic to tailor the next recommendation.</p></section>
<details id="route-guide" class="study-card"><summary>How to use this self-study roadmap</summary><div class="route-grid">
<div><h3>Read a scoped portion</h3><p>Start with the main resource and the listed sections, not an entire textbook by default. Free books, notes, videos, partial drafts and library-access books are labelled separately.</p></div>
<div><h3>Keep the mathematical thread</h3><p>Geometry and undergraduate foundations lead into networks, energy, Laplacians, spectra and diffusion. Paper-reading and writing topics can run alongside that study.</p></div>
<div><h3>Practice when you want to</h3><p>Projects, proof exercises, worked examples, hints and solutions are optional follow-up material. They do not prevent you from marking a topic studied.</p></div>
<div><h3>Continue and revisit</h3><p>Use the topic button when you finish its reading scope, or check individual learning outcomes as you go. Notes stay saved when you reopen a topic. Specializations do not affect core completion.</p></div></div></details>
<section aria-labelledby="city-directory-heading" class="city-directory"><div class="atlas-section-heading"><div><div class="section-label">Self-study guides</div><h2 id="city-directory-heading">Choose a topic</h2></div><button id="reset-city-focus" class="button alt" type="button">Follow the suggested order</button></div>
<div class="city-controls"><div><label for="city-search">Find a topic or resource</label><input id="city-search" type="search" placeholder="Try topology, Strichartz, videos or heat…"></div><div><label for="city-filter">Show topics</label><select id="city-filter"><option value="all">All topics</option><option value="ready">Ready to study</option><option value="in-progress">In progress</option><option value="complete">Studied</option><option value="elective">Specializations</option></select></div></div><p id="city-filter-status" class="muted" role="status" aria-live="polite"></p>''')
    for topic in topics.values():
        id=topic['id']; guide=topic['study']; resource=guide['primary']
        category='Specializations' if topic['optional'] else {'groundwork':'Foundations','construction':'Fractal models','analysis':'Analysis on fractals','research':'Research skills','frontier':'Further theory'}.get(topic['region'],'Foundations')
        parts.append(f'''<details class="study-card city-panel" id="{id}" data-city-panel="{id}"><summary><span class="city-panel-number">{topic['number']:02}</span><span><span class="city-panel-category">{category}</span><span class="city-panel-name">{e(topic['name'])}</span><small>{e(resource['title'])}</small></span><span class="city-panel-count" data-city-count="{id}">0 / {len(topic['goals'])} outcomes</span></summary><div class="city-body">
<section class="topic-study-guide" id="{id}-study"><p class="city-intro">{e(guide['overview'])}</p><div class="primary-resource"><div class="section-label">1 · Start with this resource</div><h3>{resource_link(resource)}</h3>{resource_meta(resource)}{resource_link(resource,'Open resource','button')}</div>
<h3>2 · What to study</h3><ol class="reading-plan">''')
        for unit in guide['units']:
            parts.append(f'<li><strong>{resource_link(unit["source"])}</strong><p>{e(unit["scope"])}</p><span class="resource-access">{e(unit["source"]["access"])}</span></li>')
        parts.append('</ol><p class="study-completion-note">Study the listed material until you can explain the main ideas in your own words. Use the book’s exercises if helpful; the projects below are optional.</p>')
        if not topic['optional']:
            parts.append(f'<div class="study-actions"><button type="button" class="button" data-complete-topic="{id}">Mark topic studied & continue</button><button type="button" class="button alt" data-focus-city="{id}">Set as current topic</button><button type="button" class="button alt" data-reopen-topic="{id}" hidden>Reopen topic</button></div><p class="focus-description" data-focus-status="{id}"></p>')
        else:
            parts.append('<p class="muted">Choose just the specialization you want. Check its outcome below after studying; you do not need to complete every option.</p>')
        parts.append(f'<details class="study-checklist" id="{id}-outcomes"><summary>Track individual learning outcomes <span data-city-count="{id}">0 / {len(topic["goals"])} outcomes</span></summary><p>These checks retain your earlier progress. Checking the full topic covers all its listed outcomes; projects are not required.</p>')
        for goal in topic['goals']:
            parts.append(f'''<div class="outcome-row" data-study-outcome="{goal['id']}"><label class="completion"><input type="checkbox" data-goal="{goal['id']}"> {e(goal['concept'].rstrip('.'))}</label><p class="outcome-source">{resource_link(goal['study']['source'])}</p><details class="outcome-note"><summary>Study notes / resource location / optional project link</summary><textarea aria-label="Notes for {e(goal['title'])}" data-note="{goal['id']}" rows="3" placeholder="Reading notes, sections covered, questions to revisit…"></textarea></details></div>''')
        parts.append('</details></section>')
        parts.append('<details class="topic-extras"><summary>3 · Alternative resources and extra reading (optional)</summary><ul class="resource-list">')
        for extra in guide['extras']:
            parts.append(f'<li>{resource_link(extra)}{resource_meta(extra)}</li>')
        parts.append('</ul></details>')
        parts.append('<details class="topic-projects"><summary>After studying · projects, examples and self-checks (optional)</summary><p>Use these to apply or deepen the reading. You can mark the topic studied without completing them.</p>')
        for goal in topic['goals']:
            parts.append(f'<details class="lesson goal-panel" id="{goal["id"]}"><summary><span><span class="goal-title">{e(goal["title"])}</span><small>Optional follow-up · {e(goal["effort"])}</small></span></summary><div class="lesson-body"><p class="goal-study-link">Study first: {resource_link(goal["study"]["source"])} — {e(goal["study"]["scope"])}</p>')
            if goal.get('legacyLesson'):
                parts.append(old[goal['legacyLesson']])
            else:
                parts.append(f'''<div class="definition"><strong>Definition / reminder</strong><p>{e(goal['definition'])}</p></div><h3>Worked example</h3><p>{e(goal['example'])}</p><h3>Optional proof or coding project</h3><p>{e(goal['task'])}</p><details class="hint"><summary>Hint</summary><p>{e(goal['hint'])}</p></details><details class="solution"><summary>Solution / self-check</summary><p>{e(goal['solution'])}</p></details><p class="criterion"><strong>Project self-check:</strong> {e(goal['done'])}</p>''')
            parts.append('</div></details>')
        parts.append('</details></div></details>')
    parts.append('''</section><details class="study-card curriculum-review" id="curriculum-review"><summary>Reading plan · scope and review</summary><p>This is a self-study guide to pure mathematics, supported by computation. The core runs from undergraduate foundations to energy, operators, spectra, diffusion and research methods. Each topic now starts with literature and a bounded reading plan; projects follow as optional practice.</p><p>The underlying mathematical review added L² completeness, closed forms, compact embedding and variational existence. References distinguish SG-specific formulas from general results, and partial/free resources from full books requiring library access.</p><p>All earlier learning-outcome flags, notes, and links are retained. Marking a topic studied records the material you covered; it does not claim that every optional proof or project was completed.</p></details>
<section class="study-card"><h2>Broader resources</h2><p><a href="../academics/graduate-math.html">Graduate Math & Opportunities</a> retains the broader textbook shelf, original projects and Lean materials.</p></section>''')
    return '\n'.join(parts)
