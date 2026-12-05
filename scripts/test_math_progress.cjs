// Regression checks for the actual shared progress module; node:test only.
const {test} = require('node:test');
const assert = require('node:assert/strict');
const P = require('../assets/js/math-progress.js');
const fs = require('node:fs');
const catalog = JSON.parse(fs.readFileSync('assets/data/math-study/legacy-catalog.json', 'utf8'));
function storage(initial) {
  const map = new Map(initial ? [[P.KEY, JSON.stringify(initial)]] : []);
  return {getItem: k => map.get(k) ?? null, setItem: (k,v) => map.set(k,v)};
}
const legacy = {schemaVersion: 2, version: 2, completedMilestones: {'ef-box': true, 'ir-question': true, 'top-basics': true}, nodeNotes: {topology: 'Keep my note'}, stageNotes: {'stage-0':'Stage evidence'}, projectNotes: {'proj-cantor-five':'Notebook'}, resourceNotes: {'falconer-fg':'chapter 2'}, paperNotes: {p: 'Proof'}, papers: [{id:'paper-custom',title:'Custom paper'}], researchIdeas:[{id:'idea-1',text:'A question'}], journal:[{id:'j-1',text:'Today'}], leanBacklog:['a lemma'], parkingPromoted:['x'], activeFocus:{mathematics:'topology'}, weeklyHours:7, customFutureField: {keep:'unknown data'}};
test('opening legacy progress is read-only and does not auto-complete research tasks', () => {
  const s=storage(legacy), before=s.getItem(P.KEY);
  assert.equal(P.next(P.read(s)),P.REQUIRED[0]);
  assert.equal(s.getItem(P.KEY),before);
});
test('all required tasks advance in explicit order, survive reload, and can be undone', () => {
  const s=storage(legacy);
  P.REQUIRED.forEach((id,i)=>{ assert.equal(P.next(P.read(s)),id); P.mark(s,id,true,true); assert.equal(P.next(JSON.parse(s.getItem(P.KEY))),P.REQUIRED[i+1]||null); });
  P.mark(s,P.REQUIRED[1],false,true);
  assert.equal(P.next(P.read(s)),P.REQUIRED[1]);
  assert.deepEqual(P.read(s).customFutureField,legacy.customFutureField);
  assert.deepEqual(P.read(s).completedMilestones,legacy.completedMilestones);
});
test('every preserved optional milestone is irrelevant to the required selector',()=>{
  const s=storage(legacy);
  for(const item of [...catalog.nodes,...catalog.projects,...catalog.lean]) for(const m of item.milestones){P.mark(s,m.id,true);assert.equal(P.next(P.read(s)),P.REQUIRED[0]);}
  P.mark(s,P.REQUIRED[0],true,true);
  for(const id of Object.keys(P.read(s).completedMilestones)){P.mark(s,id,false);assert.equal(P.next(P.read(s)),P.REQUIRED[1]);}
});
test('legacy JSON import/export round trip preserves every old field and unknown entries',()=>{
  const s=storage(); P.importJSON(s,JSON.stringify(legacy));
  const exported=JSON.stringify(P.read(s)); const fresh=storage(); P.importJSON(fresh,exported);
  for(const [k,v] of Object.entries(legacy)) assert.deepEqual(JSON.parse(fresh.getItem(P.KEY))[k],v);
  assert.equal(P.next(P.read(fresh)),P.REQUIRED[0]);
});
test('merge keeps notes, both conflicting snapshots, arrays, and true completions',()=>{
  const s=storage(legacy);
  P.note(s,P.REQUIRED[0],'Evidence');P.mark(s,P.REQUIRED[0],true,true);
  P.importJSON(s,JSON.stringify({...legacy,completedMilestones:{'ef-box':false,'ca-holomorphic':true},nodeNotes:{topology:'Imported version'},journal:[{id:'j-2',text:'Other day'}]}));
  const result=P.read(s);
  assert.equal(result.nodeNotes.topology,'Keep my note');assert.equal(result.completedMilestones['ef-box'],true);
  assert.equal(result.completedMilestones['ca-holomorphic'],true); assert.equal(result.journal.length,2);
  assert.equal(result.studyImportBackups.at(-1).incoming.nodeNotes.topology,'Imported version');
  assert.equal(result.fractalStudy.notes[P.REQUIRED[0]],'Evidence');assert.equal(P.next(result),P.REQUIRED[1]);
});
test('invalid imports and quota failures leave saved bytes intact',()=>{
  const s=storage(legacy), before=s.getItem(P.KEY);
  for(const bad of ['{','{}','[]','{"completedMilestones": []}','{"completedMilestones":{"x":"yes"}}','{"completedMilestones":{},"fractalStudy":{"completedMilestones":[]}}'])assert.throws(()=>P.importJSON(s,bad));
  assert.equal(s.getItem(P.KEY),before);
  s.setItem=()=>{throw new Error('Quota exceeded');};assert.throws(()=>P.mark(s,P.REQUIRED[0],true,true));assert.equal(s.getItem(P.KEY),before);
});
test('fresh reads preserve concurrent reference and required updates',()=>{
  const s=storage(legacy);P.mark(s,P.REQUIRED[0],true,true);P.mark(s,'ca-holomorphic',true);P.note(s,P.REQUIRED[1],'proof');
  const v=P.read(s);assert.equal(P.next(v),P.REQUIRED[1]);assert.equal(v.completedMilestones['ca-holomorphic'],true);assert.equal(v.fractalStudy.notes[P.REQUIRED[1]],'proof');
});
test('the original five research flags and notes survive the expanded curriculum without inferred credit',()=>{
  const ids=['fractal-box-evidence','fractal-endpoint-covers','fractal-ifs-separation','fractal-reproduce-result','fractal-question-plan'];
  const old={...legacy,fractalStudy:{version:1,completedMilestones:Object.fromEntries(ids.map(id=>[id,true])),notes:{'fractal-box-evidence':'Original notebook'}}};
  const s=storage(old),before=s.getItem(P.KEY),v=P.read(s);
  assert.equal(s.getItem(P.KEY),before);
  assert.equal(P.REQUIRED.filter(id=>v.fractalStudy.completedMilestones[id]).length,5);
  assert.equal(P.next(v),'trailhead-proof');
  P.mark(s,'trailhead-proof',true,true);
  for(const id of ids)assert.equal(P.read(s).fractalStudy.completedMilestones[id],true);
  assert.equal(P.read(s).fractalStudy.notes['fractal-box-evidence'],'Original notebook');
});
test('core recommendations always satisfy their graph dependencies',()=>{
  const s=storage(); let iterations=0;
  while(P.next(P.read(s))){
    const state=P.read(s),id=P.next(state),goal=P.GOALS[id];
    assert.equal(goal.optional,false);
    for(const prerequisite of goal.requires)assert.equal(state.fractalStudy?.completedMilestones[prerequisite],true);
    P.mark(s,id,true,true);assert.ok(++iterations<=P.REQUIRED.length);
  }
  assert.equal(iterations,P.REQUIRED.length);
});
test('focusing Research Harbor suggests its nearest connections and opens research early',()=>{
  const s=storage();P.focus(s,'city-harbor');
  assert.equal(P.next(P.read(s)),'fractal-box-evidence');
  P.mark(s,'fractal-box-evidence',true,true);
  assert.equal(P.next(P.read(s)),'fractal-ifs-separation');
  P.mark(s,'fractal-ifs-separation',true,true);
  assert.equal(P.next(P.read(s)),'harbor-reading');
  assert.notEqual(P.read(s).fractalStudy.completedMilestones['hilbert-forms'],true);
  assert.equal(P.cityProgress(P.read(s),'city-harbor').status,'in-progress');
  P.focus(s,null);assert.equal(P.next(P.read(s)),'trailhead-proof');
});
test('all elective goals preserve both the current recommendation and core progress',()=>{
  const s=storage();P.focus(s,'city-energy');const before=P.next(P.read(s));
  for(const goal of Object.values(P.GOALS).filter(g=>g.optional))P.mark(s,goal.id,true,true);
  const state=P.read(s);
  assert.equal(P.next(state),before);
  assert.equal(P.REQUIRED.filter(id=>state.fractalStudy.completedMilestones[id]).length,0);
  assert.equal(P.cityProgress(state,'city-branches').status,'complete');
  assert.throws(()=>P.focus(s,'city-branches'));
});
test('undoing a foundation preserves later assessments but repairs the recommendation',()=>{
  const s=storage();for(const id of P.REQUIRED)P.mark(s,id,true,true);
  P.mark(s,'energy-renormalization',false,true);P.focus(s,'city-energy');
  assert.equal(P.next(P.read(s)),'energy-renormalization');
  assert.equal(P.read(s).fractalStudy.completedMilestones['spectral-decimation'],true);
});
test('focus and evidence survive an export/import round trip',()=>{
  const s=storage();P.focus(s,'city-networks');P.note(s,'network-harmonic','Exact rational solution');
  const fresh=storage();P.importJSON(fresh,JSON.stringify(P.read(s)));
  assert.equal(P.read(fresh).fractalStudy.focusCity,'city-networks');
  assert.equal(P.read(fresh).fractalStudy.notes['network-harmonic'],'Exact rational solution');
  assert.equal(P.next(P.read(fresh)),P.next(P.read(s)));
});
test('marking a topic studied covers its outcomes and retains other progress and notes',()=>{
  const s=storage(legacy);P.mark(s,'fractal-box-evidence',true,true);P.note(s,'trailhead-proof','Existing notes');
  P.markTopic(s,'city-trailhead',true);
  const state=P.read(s);
  assert.equal(P.cityProgress(state,'city-trailhead').status,'complete');
  for(const g of P.CITIES['city-trailhead'].goals)assert.equal(state.fractalStudy.completedMilestones[g.id],true);
  assert.equal(state.fractalStudy.completedMilestones['fractal-box-evidence'],true);
  assert.equal(state.fractalStudy.notes['trailhead-proof'],'Existing notes');
  assert.deepEqual(state.completedMilestones,legacy.completedMilestones);
});
test('the full self-study route advances through sixteen topics without optional projects',()=>{
  const s=storage();let topics=0;
  while(P.next(P.read(s))){
    const next=P.next(P.read(s));P.markTopic(s,P.GOALS[next].cityId,true);
    assert.ok(++topics<=16);
  }
  assert.equal(topics,16);
  assert.equal(P.REQUIRED.filter(id=>P.read(s).fractalStudy.completedMilestones[id]).length,68);
  assert.equal(P.cityProgress(P.read(s),'city-branches').completed,0);
});
test('reopening one topic preserves notes and other studied topics',()=>{
  const s=storage();P.markTopic(s,'city-trailhead');P.markTopic(s,'city-cantor');
  P.note(s,'trailhead-proof','Keep this reading note');P.markTopic(s,'city-trailhead',false);
  assert.equal(P.cityProgress(P.read(s),'city-trailhead').completed,0);
  assert.equal(P.cityProgress(P.read(s),'city-cantor').status,'complete');
  assert.equal(P.read(s).fractalStudy.notes['trailhead-proof'],'Keep this reading note');
});
