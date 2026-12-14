(function(){
 'use strict';
 const P=window.MathProgress, books=window.MathReadingCatalog;
 function render(){
  const saved=P.read(localStorage).readingResources||{};
  document.querySelectorAll('[data-book-field]').forEach(el=>{if(document.activeElement!==el)el.value=saved[el.dataset.bookId]?.[el.dataset.bookField]??(el.tagName==='SELECT'?el.options[0].value:'');});
  document.querySelectorAll('[data-reading]').forEach(el=>{el.value=saved[el.dataset.reading]?.units?.[el.dataset.unit]||'not-started';});
  document.querySelectorAll('[data-location]').forEach(el=>{const b=saved[el.dataset.location]||{};el.textContent=[b.status==='reading'?'Reading':b.status==='read'?'Read':'',b.page?'Page '+b.page:'',b.section].filter(Boolean).join(' · ');});
  document.querySelectorAll('[data-resume]').forEach(el=>{const book=books.find(b=>b.id===el.dataset.resume),s=saved[book.id]||{};const url=new URL(book.url);if(/\.pdf$/i.test(url.pathname)&&s.pageKind==='pdf'&&s.page)url.hash='page='+s.page;el.href=url.href;el.textContent=url.hash.startsWith('#page=')?'Resume PDF at page '+s.page+' ↗':'Open resource / companion site ↗';});
 }
 function update(event){
  const el=event.target;
  if(!el.matches('[data-book-field],[data-reading]'))return;
  if(el.type==='number'&&!el.validity.valid)return;
  try{
   const state=P.read(localStorage),id=el.dataset.bookId||el.dataset.reading;
   const saved={...state.readingResources?.[id]};
   if(el.dataset.unit)saved.units={...saved.units,[el.dataset.unit]:el.value};
   else saved[el.dataset.bookField]=el.type==='number'?(el.value?Number(el.value):null):el.value;
   state.readingResources={...state.readingResources,[id]:saved};P.save(localStorage,state);render();
   document.getElementById('progress-status').textContent='Reading position saved in this browser.';
  }catch(_){document.getElementById('progress-status').textContent='Could not save the reading position. Export a backup before continuing.';}
 }
 document.addEventListener('input',update);document.addEventListener('change',update);
 function filter(){const q=document.getElementById('reading-search').value.toLowerCase().trim();let n=0;document.querySelectorAll('[data-book]').forEach(el=>{el.hidden=!el.textContent.toLowerCase().includes(q);if(!el.hidden)n++;});document.getElementById('reading-results').textContent=n+' resources';}
 document.getElementById('reading-search').addEventListener('input',filter);
 window.addEventListener('hashchange',()=>{const el=document.getElementById(location.hash.slice(1));if(el?.matches('[data-book]')&&el.hidden){document.getElementById('reading-search').value='';filter();el.open=true;el.scrollIntoView();}});
 window.addEventListener('math-progress-updated',render);window.addEventListener('storage',render);P.subscribe(render);render();filter();
})();
