/* UI for the static study pages. No React runtime or generated bundle edits. */
(function () {
  'use strict';
  const P = window.MathProgress;
  const $ = s => document.querySelector(s);
  const $$ = s => [...document.querySelectorAll(s)];
  const page = document.body.dataset.studyPage;
  const curriculum = window.FractalCurriculum;
  let current = null;
  let catalog = null;
  let lastState = null;
  function status(message, error = false) {
    const el = $('#progress-status');
    el.textContent = message;
    el.classList.toggle('error', error);
  }
  function attempt(action, message) {
    try { action(); render(); if (message) status(message); return true; }
    catch (err) { status('Could not save progress: ' + err.message + ' Your previous saved data was kept. Export a backup before continuing.', true); render(); return false; }
  }
  function render() {
    let state;
    try { state = P.read(localStorage); }
    catch (err) { status('Could not read saved progress: ' + err.message + ' Nothing has been replaced. Restore a valid backup before saving.', true); return; }
    lastState = state;
    const done = state.fractalStudy?.completedMilestones || {};
    $$('[data-required], [data-goal]').forEach(input => { input.checked = done[input.dataset.goal || input.dataset.required] === true; });
    $$('[data-legacy]').forEach(input => { input.checked = state.completedMilestones[input.dataset.legacy] === true; });
    $$('[data-note]').forEach(input => { if (document.activeElement !== input) input.value = state.fractalStudy?.notes?.[input.dataset.note] || ''; });
    $$('[data-legacy-note]').forEach(input => { if (document.activeElement !== input) input.value = state.nodeNotes?.[input.dataset.legacyNote] || ''; });
    $$('[data-project-note]').forEach(input => { if (document.activeElement !== input) input.value = state.projectNotes?.[input.dataset.projectNote] || ''; });
    $$('[data-step-status]').forEach(el => { el.textContent = done[el.dataset.stepStatus] === true ? 'Complete' : 'Not complete'; });
    if (catalog) {
      const all = [...catalog.nodes, ...catalog.projects, ...catalog.lean];
      $$('[data-legacy-count]').forEach(el => {
        const item = all.find(n => n.id === el.dataset.legacyCount);
        if (item) el.textContent = item.milestones.filter(m => state.completedMilestones[m.id] === true).length + ' / ' + item.milestones.length + ' complete';
      });
    }
    if (page !== 'fractal') return;
    renderCities(state);
    current = P.next(state);
    const count = P.REQUIRED.filter(id => done[id] === true).length;
    const coreTopics=curriculum.cities.filter(topic=>!topic.optional);
    const studied=coreTopics.filter(topic=>P.cityProgress(state,topic.id).status==='complete').length;
    $('#path-count').textContent = studied + ' / ' + coreTopics.length + ' core topics studied';
    $('#path-progress').value = studied;
    $('#outcome-count').textContent = count + ' / ' + P.REQUIRED.length + ' learning outcomes covered';
    $('#next-done').hidden = current === null;
    if (!current) {
      $('#next-heading').textContent = 'Core self-study plan complete';
      $('#next-task').textContent = 'Your core study topics are covered. Choose a project, revisit your notes, or continue with a specialization.';
      $('#next-effort').textContent = 'Continue at your own pace';
      $('#next-criterion').textContent = 'Reopen any topic when you want to revisit its reading. Optional projects and further resources remain available.';
      $('#next-link').href = '#city-research';
      $('#next-link').textContent = 'Explore research projects';
      $('#next-city').textContent = 'Research continues';
      $('#next-connection').textContent = 'Elective branches remain available without changing core completion.';
      $('.next-reading').hidden = true;
    } else {
      const goal = P.GOALS[current];
      const city = P.CITIES[goal.cityId];
      const source=city.study.primary;
      $('#next-heading').textContent = city.name;
      $('#next-task').textContent = city.study.overview;
      $('#next-effort').textContent = 'Self-paced · follow the scoped reading guide';
      $('#next-criterion').textContent = 'You have worked through the listed reading, can explain its main ideas, and have recorded any gaps to revisit. Projects and extra material are optional.';
      $('#next-city').textContent = 'Recommended self-study';
      $('.next-reading').hidden = false;
      $('#next-resource-title').textContent = source.title;
      $('#next-resource-title').href = '#reading-'+source.id;
      $('#next-resource-meta').textContent = source.author + ' · ' + source.kind + ' · ' + source.access;
      $('#next-link').href = '#' + city.id + '-study';
      $('#next-link').textContent = 'View study guide';
      const focus = P.CITIES[state.fractalStudy?.focusCity];
      $('#next-connection').textContent = focus && focus.id !== city.id ?
        (P.cityProgress(state,focus.id).status === 'complete' ? focus.name + ' is studied. Here is another suggested topic.' : 'Suggested background for ' + focus.name + '. You can still open any topic directly.') :
        focus ? 'Following your current topic. You can change topics at any time.' : 'Following the suggested order. Select a current topic below to choose another direction.';
    }
  }
  function renderCities(state) {
    const done = state.fractalStudy?.completedMilestones || {};
    let completedCities = 0;
    for (const city of curriculum.cities) {
      const progress = P.cityProgress(state,city.id);
      if (!city.optional && progress.status === 'complete') completedCities++;
      $$('[data-city-count="' + city.id + '"]').forEach(el => { el.textContent = progress.completed + ' / ' + progress.total + (city.optional ? ' options' : ' covered'); });
      const panel = document.getElementById(city.id);
      panel.dataset.state = progress.status;
      const map = $('[data-map-city="' + city.id + '"]');
      map.dataset.state = progress.status;
      map.setAttribute('aria-label',city.name + ', ' + progress.completed + ' of ' + progress.total + ' learning outcomes covered' + (city.optional ? ', specialization' : ', ' + progress.status.replace('-', ' ')));
      map.classList.toggle('current-city',state.fractalStudy?.focusCity === city.id);
      const focus = $('[data-focus-status="' + city.id + '"]');
      if (focus) focus.textContent = state.fractalStudy?.focusCity === city.id ? 'Your current topic. Up next follows this study guide or suggests useful background.' : '';
      const complete=$('[data-complete-topic="'+city.id+'"]');
      if(complete){complete.disabled=progress.status==='complete';complete.textContent=complete.disabled?'Topic studied':'Mark topic studied & continue';}
      const reopen=$('[data-reopen-topic="'+city.id+'"]');
      if(reopen)reopen.hidden=progress.status!=='complete';
    }
    $('#cities-count').textContent = completedCities + ' / ' + curriculum.cities.filter(c => !c.optional).length + ' core topics studied';
    $$('[data-study-outcome]').forEach(panel=>panel.classList.toggle('outcome-covered',done[panel.dataset.studyOutcome]===true));
    filterCities();
  }
  function filterCities() {
    if (page !== 'fractal' || !lastState) return;
    const query = $('#city-search').value.trim().toLowerCase();
    const filter = $('#city-filter').value;
    let visible = 0;
    for (const city of curriculum.cities) {
      const progress = P.cityProgress(lastState,city.id);
      const text = [city.name,city.study.overview,...city.study.units.flatMap(u=>[u.scope,u.source.title,u.source.author,u.source.kind]),...city.study.extras.flatMap(r=>[r.title,r.author,r.kind]),...city.goals.flatMap(g => [g.title,g.concept])].join(' ').toLowerCase();
      const matchesFilter = filter === 'all' || (filter === 'elective' ? city.optional : filter === 'ready' ? !city.optional && progress.canVisit : progress.status === filter);
      const show = (!query || text.includes(query)) && matchesFilter;
      document.getElementById(city.id).hidden = !show;
      if (show) visible++;
    }
    $('#city-filter-status').textContent = visible + ' of ' + curriculum.cities.length + ' topics shown' + (visible === 0 ? '. Try a broader topic or choose All topics.' : '.');
  }
  function openHash() {
    const id = decodeURIComponent(location.hash.slice(1));
    if (!id) return;
    const target = document.getElementById(id);
    if (target) {
      const city = target.closest('[data-city-panel]');
      if (city && ($('#city-search').value || $('#city-filter').value !== 'all')) {
        $('#city-search').value = ''; $('#city-filter').value = 'all'; filterCities();
      }
      let el = target;
      while (el) { if (el.tagName === 'DETAILS') el.open = true; el = el.parentElement; }
      target.scrollIntoView({block: 'start'});
    } else if (page === 'fractal' && catalog) {
      const normalized = id.replace(/^(node|project|resource|lean|stage)-/, '');
      const candidates = [...catalog.nodes, ...catalog.projects, ...catalog.lean, ...catalog.stages, ...catalog.resources];
      const item = candidates.find(n => n.id === id || n.id === normalized || 'resource-' + n.id === id);
      if (item) location.replace('../academics/graduate-math.html#' + (catalog.resources.includes(item) ? 'resource-' : '') + item.id);
    }
  }
  function exportText() { return JSON.stringify(P.read(localStorage), null, 2); }
  $('#export-progress').addEventListener('click', () => {
    try {
      const text = exportText();
      $('#progress-json').value = text;
      const url = URL.createObjectURL(new Blob([text], {type: 'application/json'}));
      const a = document.createElement('a'); a.href = url; a.download = 'fractal-roadmap-progress.json';
      a.click(); setTimeout(() => URL.revokeObjectURL(url), 1000);
      status('Exported all progress, including legacy entries and research-path notes.');
    } catch (err) { status(err.message, true); }
  });
  $('#show-json').addEventListener('click', () => { try { $('#progress-json').value = exportText(); status('Current complete backup shown.'); } catch (err) { status(err.message, true); } });
  function importText(text) {
    attempt(() => P.importJSON(localStorage, text), 'Imported and merged. Existing entries and both conflict snapshots are preserved.');
  }
  $('#import-json').addEventListener('click', () => importText($('#progress-json').value));
  $('#import-file').addEventListener('change', async event => {
    const file = event.target.files[0];
    if (file) { try { importText(await file.text()); } catch (err) { status(err.message, true); } }
    event.target.value = '';
  });
  document.addEventListener('change', event => {
    const el = event.target;
    if (el.matches('[data-required], [data-goal]')) {
      const id = el.dataset.goal || el.dataset.required;
      attempt(() => P.mark(localStorage, id, el.checked, true), P.GOALS[id].optional ? 'Specialization progress saved. Core completion is unchanged.' : 'Learning outcome saved. Topic progress is updated.');
    } else if (el.matches('[data-legacy]')) {
      attempt(() => P.mark(localStorage, el.dataset.legacy, el.checked), 'Reference progress saved. The required path is unchanged.');
    }
  });
  // Save on each input so a reload or route change cannot discard a focused note.
  document.addEventListener('input', event => {
    const el = event.target;
    if (el.matches('[data-note]')) attempt(() => P.note(localStorage, el.dataset.note, el.value));
    if (el.matches('[data-legacy-note], [data-project-note]')) {
      attempt(() => {
        const state = P.read(localStorage);
        const field = el.dataset.legacyNote ? 'nodeNotes' : 'projectNotes';
        const id = el.dataset.legacyNote || el.dataset.projectNote;
        state[field] = {...state[field], [id]: el.value};
        P.save(localStorage, state);
      });
    }
  });
  if ($('#next-done')) $('#next-done').addEventListener('click', () => {
    if (!current) return;
    // Recheck against current storage in case another page changed the path.
    const id = current;
    const saved = attempt(() => { if (P.next(P.read(localStorage)) !== id) throw new Error('Progress changed in another tab. Review the refreshed Up next card.'); P.markTopic(localStorage,P.GOALS[id].cityId,true); }, 'Topic marked studied. Up next is updated.');
    if (saved) $('#completion-announcement').textContent = 'Topic marked studied. ' + (current ? 'Next: ' + P.CITIES[P.GOALS[current].cityId].name : 'Core self-study plan complete.');
  });
  if (page === 'fractal') {
    $('#city-search').addEventListener('input',filterCities);
    $('#city-filter').addEventListener('change',filterCities);
    $$('[data-focus-city]').forEach(button => button.addEventListener('click',() => {
      if (attempt(() => P.focus(localStorage,button.dataset.focusCity),'Current topic saved. Up next follows its study guide and recommended background.')) $('#up-next').scrollIntoView({block:'start'});
    }));
    $('#reset-city-focus').addEventListener('click',() => {
      if (attempt(() => P.focus(localStorage,null),'Returned to the suggested route. Your completed goals and notes are unchanged.')) $('#up-next').scrollIntoView({block:'start'});
    });
    $$('[data-complete-topic]').forEach(button=>button.addEventListener('click',()=>{
      if(attempt(()=>P.markTopic(localStorage,button.dataset.completeTopic,true),'Topic marked studied. Projects remain optional.'))$('#up-next').scrollIntoView({block:'start'});
    }));
    $$('[data-reopen-topic]').forEach(button=>button.addEventListener('click',()=>{
      attempt(()=>P.markTopic(localStorage,button.dataset.reopenTopic,false),'Topic reopened. All notes and other topics are retained.');
    }));
  }
  window.addEventListener('storage', event => { if (event.key === P.KEY) render(); });
  window.addEventListener('pageshow', render);
  window.addEventListener('hashchange', openHash);
  $('#next-link')?.addEventListener('click', () => { if (location.hash === $('#next-link').hash) openHash(); });
  window.addEventListener('math-progress-updated',render);
  render(); openHash();
  fetch('../assets/data/math-study/legacy-catalog.json').then(r => { if (!r.ok) throw new Error('Catalogue unavailable'); return r.json(); }).then(data => {
    catalog = data; render();
    // Only unresolved legacy fragments need another lookup. Re-scrolling an
    // already opened lesson after the fetch can interrupt typing or a click.
    if (location.hash && !document.getElementById(decodeURIComponent(location.hash.slice(1)))) openHash();
  }).catch(() => status('Resource counts could not load. Study content and saved progress still work.', true));
})();
