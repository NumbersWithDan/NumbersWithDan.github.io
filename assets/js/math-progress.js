/* Shared, additive storage for the research path and the original tracker. */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory(require('./fractal-curriculum.js'));
  else root.MathProgress = factory(root.FractalCurriculum);
})(typeof globalThis !== 'undefined' ? globalThis : this, function (curriculum) {
  'use strict';
  const KEY = 'fractal-roadmap-progress-v1';
  let activeKey = KEY;
  const subscribers = new Set();
  function setAccount(id) { activeKey = id ? KEY + ':account:' + id : KEY; }
  function subscribe(fn) { subscribers.add(fn); return () => subscribers.delete(fn); }
  const GOALS = Object.assign(Object.create(null),Object.fromEntries(curriculum.cities.flatMap(c => c.goals).map(g => [g.id, g])));
  const CITIES = Object.assign(Object.create(null),Object.fromEntries(curriculum.cities.map(c => [c.id,c])));
  const REQUIRED = curriculum.required;
  const object = v => v !== null && typeof v === 'object' && !Array.isArray(v);
  const copy = v => JSON.parse(JSON.stringify(v));
  function validate(v) {
    if (!object(v) || !object(v.completedMilestones) || Object.values(v.completedMilestones).some(x => typeof x !== 'boolean')) {
      throw new Error('Expected a tracker JSON object with a completedMilestones map of true/false values. Nothing was changed.');
    }
    if (v.fractalStudy !== undefined && (!object(v.fractalStudy) || !object(v.fractalStudy.completedMilestones) || Object.values(v.fractalStudy.completedMilestones).some(x => typeof x !== 'boolean') || (v.fractalStudy.notes !== undefined && !object(v.fractalStudy.notes)))) {
      throw new Error('Invalid research-path progress. Nothing was changed.');
    }
    return v;
  }
  function read(storage) {
    const raw = storage.getItem(activeKey);
    return raw ? validate(JSON.parse(raw)) : {schemaVersion: 2, version: 2, completedMilestones: {}};
  }
  function save(storage, state) {
    validate(state);
    const before=read(storage);
    storage.setItem(activeKey, JSON.stringify(state));
    subscribers.forEach(fn => fn(state,before,activeKey));
    return state;
  }
  function ready(state) {
    const done = state.fractalStudy?.completedMilestones || {};
    return REQUIRED.filter(id => done[id] !== true && GOALS[id].requires.every(p => done[p] === true));
  }
  function next(state) {
    const available = ready(state);
    const focus = CITIES[state.fractalStudy?.focusCity];
    if (focus && !focus.optional) {
      const local = available.find(id => GOALS[id].cityId === focus.id);
      if (local) return local;
      // If this city needs a connection first, suggest its nearest available
      // prerequisite. Browsing and manual assessment are never locked.
      const done = state.fractalStudy?.completedMilestones || {};
      const needs = new Set();
      function visit(id) {
        if (done[id] === true || needs.has(id)) return;
        needs.add(id); GOALS[id].requires.forEach(visit);
      }
      focus.goals.filter(g => !g.optional).forEach(g => visit(g.id));
      const connection = available.find(id => needs.has(id));
      if (connection) return connection;
    }
    return available[0] || null;
  }
  function focus(storage, cityId) {
    if (cityId !== null && (!CITIES[cityId] || CITIES[cityId].optional)) throw new Error('Choose a core topic for Up next. Specialties stay optional.');
    const state = read(storage);
    state.fractalStudy = {...state.fractalStudy, version: 1, completedMilestones: {...state.fractalStudy?.completedMilestones}, focusCity: cityId};
    return save(storage,state);
  }
  function cityProgress(state, cityId) {
    const city = CITIES[cityId];
    const done = state.fractalStudy?.completedMilestones || {};
    const total = city.goals.length;
    const completed = city.goals.filter(g => done[g.id] === true).length;
    const canVisit = city.goals.some(g => !done[g.id] && g.requires.every(p => done[p] === true));
    const started = completed > 0 || city.goals.some(g => state.fractalStudy?.notes?.[g.id]) || state.fractalStudy?.focusCity === cityId;
    return {total, completed, canVisit, started, status: completed === total ? 'complete' : started ? 'in-progress' : canVisit ? 'ready' : 'connections'};
  }
  function mark(storage, id, checked, required = false) {
    const state = read(storage); // Always read latest state, including writes in other tabs.
    if (required) {
      if (!GOALS[id]) throw new Error('Unknown research milestone');
      state.fractalStudy = {...state.fractalStudy, version: 1, completedMilestones: {...state.fractalStudy?.completedMilestones, [id]: checked}};
    } else state.completedMilestones = {...state.completedMilestones, [id]: checked};
    return save(storage, state);
  }
  function note(storage, id, text) {
    const state = read(storage);
    state.fractalStudy = {...state.fractalStudy, version: 1, completedMilestones: {...state.fractalStudy?.completedMilestones}, notes: {...state.fractalStudy?.notes, [id]: text}};
    return save(storage, state);
  }
  function markTopic(storage, id, checked = true) {
    const topic=CITIES[id];
    if (!topic) throw new Error('Unknown study topic');
    const state=read(storage);
    const completed={...state.fractalStudy?.completedMilestones};
    topic.goals.forEach(goal => { completed[goal.id]=checked; });
    state.fractalStudy={...state.fractalStudy,version:1,completedMilestones:completed};
    return save(storage,state);
  }
  // Retain both sides of conflicts. Existing local scalar values take priority;
  // completion maps union true values; arrays union by value, never truncate.
  function merge(local, incoming, path = '') {
    if (object(local) && object(incoming)) {
      const result = Object.create(null);
      for (const k of new Set([...Object.keys(local), ...Object.keys(incoming)])) {
        result[k] = Object.hasOwn(local,k) ? (Object.hasOwn(incoming,k) ? merge(local[k], incoming[k], path + '/' + k) : copy(local[k])) : copy(incoming[k]);
      }
      return result;
    }
    if (Array.isArray(local) && Array.isArray(incoming)) {
      return [...new Map([...local, ...incoming].map(v => [JSON.stringify(v), copy(v)])).values()];
    }
    if (path.includes('/completedMilestones/') && typeof local === 'boolean' && typeof incoming === 'boolean') return local || incoming;
    return copy(local);
  }
  function importJSON(storage, text) {
    const incoming = validate(JSON.parse(text));
    const local = read(storage);
    const merged = merge(local, incoming);
    const withoutBackups = value => Object.fromEntries(Object.entries(value).filter(([k]) => k !== 'studyImportBackups'));
    merged.studyImportBackups = [...(local.studyImportBackups || []), ...(incoming.studyImportBackups || []), {at: new Date().toISOString(), local: withoutBackups(local), incoming: withoutBackups(incoming)}];
    return save(storage, merged); // Quota errors leave the previous entry intact.
  }
  return {KEY, REQUIRED, GOALS, CITIES, read, save, ready, next, focus, cityProgress, mark, markTopic, note, importJSON, setAccount, subscribe};
});
