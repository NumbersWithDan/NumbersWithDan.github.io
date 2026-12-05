/* Keep the preserved React export in sync without touching generated bundles. */
(function () {
  'use strict';
  const key = 'fractal-roadmap-progress-v1';
  function returnLink() {
    if (!document.body || document.getElementById('graduate-return')) return;
    const link = document.createElement('a');
    link.id = 'graduate-return';
    link.href = '../academics/graduate-math.html';
    link.textContent = 'Return to Graduate Math';
    link.style.cssText = 'position:fixed;bottom:12px;left:12px;z-index:100;background:var(--card);color:var(--foreground);border:1px solid var(--border);border-radius:8px;padding:8px 12px;font:14px system-ui';
    document.body.appendChild(link);
  }
  // The old provider first persists from an effect after hydration. Wait for
  // that signal before inserting external UI into the React-owned document.
  const originalSet = Storage.prototype.setItem;
  Storage.prototype.setItem = function (name, value) {
    const result = originalSet.call(this, name, value);
    if (name === key) requestAnimationFrame(returnLink);
    return result;
  };
  // The old provider reads storage only on mount. A reload is its supported way
  // to receive external writes, including the new additive research-path fields.
  window.addEventListener('storage', event => { if (event.key === key) location.reload(); });
  window.addEventListener('pageshow', event => { if (event.persisted) location.reload(); });
})();
