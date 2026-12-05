/* Filter the reference library without changing saved progress. */
(function () {
  'use strict';
  const input=document.getElementById('library-search');
  if (!input) return;
  const sections=[...document.querySelectorAll('[data-library-section]')];
  const tiles=[...document.querySelectorAll('.library-tile')];
  const normalize=text=>text.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
  const texts=sections.map(section=>normalize(section.textContent));
  function filter() {
    const words=normalize(input.value).trim().split(/\s+/).filter(Boolean);
    let count=0;
    sections.forEach((section,i)=>{
      const shown=words.every(word=>texts[i].includes(word));
      section.hidden=!shown; tiles[i].hidden=!shown;
      if (shown) count++;
    });
    document.getElementById('library-results').textContent=count+' of '+sections.length+' subject collections'+(words.length?' match':'');
    document.getElementById('library-empty').hidden=count!==0;
  }
  input.addEventListener('input',filter);
  // Deep links must remain usable even when a previous search hid a section.
  window.addEventListener('hashchange',()=>{
    let target; try {target=document.getElementById(decodeURIComponent(location.hash.slice(1)));} catch (_) {return;}
    const section=target?.closest('[data-library-section]');
    if(section?.hidden){input.value='';filter();target.scrollIntoView({block:'start'});}
  });
  filter();
})();
