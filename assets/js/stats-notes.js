(() => {
  'use strict';
  const key = 'nwd-stats-v1';
  let state = { reviewed: [], last: null };
  try {
    const saved = JSON.parse(localStorage.getItem(key));
    if (saved && Array.isArray(saved.reviewed)) state = saved;
  } catch (_) { /* Notes remain readable when storage is unavailable. */ }
  const save = () => { try { localStorage.setItem(key, JSON.stringify(state)); } catch (_) {} };
  const article = document.querySelector('[data-module]');
  const navigation = document.querySelector('.stats-navigation');
  if (navigation) {
    const narrow = window.matchMedia('(max-width: 900px)');
    const sizeNavigation = () => { navigation.open = !narrow.matches; };
    sizeNavigation();
    narrow.addEventListener('change', sizeNavigation);
  }
  if (article) {
    const slug = article.dataset.module;
    state.last = slug;
    save();
    const complete = document.querySelector('[data-complete]');
    complete.checked = state.reviewed.includes(slug);
    complete.addEventListener('change', () => {
      state.reviewed = state.reviewed.filter(s => s !== slug);
      if (complete.checked) state.reviewed.push(slug);
      save();
    });
  }
  const toggle = document.querySelector('[data-toggle-solutions]');
  if (toggle) toggle.addEventListener('click', () => {
    const details = [...document.querySelectorAll('details[data-solution]')];
    const open = details.some(d => !d.open);
    details.forEach(d => { d.open = open; });
    toggle.textContent = open ? 'Hide all solutions' : 'Show all solutions';
  });
  const print = document.querySelector('[data-print]');
  if (print) print.addEventListener('click', () => window.print());
  // Print the complete resource even when solutions are collapsed on screen.
  let printState = [];
  window.addEventListener('beforeprint', () => {
    printState = [...document.querySelectorAll('details')].map(d => [d, d.open]);
    printState.forEach(([d]) => { d.open = true; });
  });
  window.addEventListener('afterprint', () => printState.forEach(([d, open]) => { d.open = open; }));
  const cards = [...document.querySelectorAll('[data-search]')];
  cards.forEach(c => { c.querySelector('.stats-reviewed').hidden = !state.reviewed.includes(c.dataset.card); });
  const progress = document.getElementById('stats-progress');
  if (progress) progress.textContent = `${cards.filter(c => state.reviewed.includes(c.dataset.card)).length} of ${cards.length} pages reviewed. Progress is saved only in this browser.`;
  const last = cards.find(c => c.dataset.card === state.last);
  const resume = document.getElementById('stats-resume');
  if (last && resume) { resume.href = last.querySelector('a').getAttribute('href'); resume.hidden = false; }
  const search = document.getElementById('stats-search');
  if (search) search.addEventListener('input', () => {
    const words = search.value.toLowerCase().trim().split(/\s+/).filter(Boolean);
    let count = 0;
    cards.forEach(c => {
      c.hidden = !words.every(w => c.dataset.search.toLowerCase().includes(w));
      if (!c.hidden) count++;
    });
    document.querySelectorAll('.stats-course').forEach(s => { s.hidden = ![...s.querySelectorAll('[data-search]')].some(c => !c.hidden); });
    document.getElementById('stats-empty').hidden = count !== 0;
    document.getElementById('stats-search-status').textContent = `${count} of ${cards.length} pages shown.`;
  });
})();
