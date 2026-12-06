(function () {
  const q = document.getElementById('q');
  const grid = document.getElementById('tool-grid');
  const empty = document.getElementById('empty');
  const chips = document.querySelectorAll('[data-filter]');
  if (!grid) return;

  const cards = Array.from(grid.querySelectorAll('[data-tool]'));
  let mode = 'all';

  function apply() {
    const term = (q && q.value || '').trim().toLowerCase();
    let shown = 0;
    cards.forEach((card) => {
      const hay = card.getAttribute('data-search') || '';
      const price = card.getAttribute('data-pricing') || '';
      const api = card.getAttribute('data-api') === '1';
      const mcp = card.getAttribute('data-mcp') === '1';
      let ok = !term || hay.includes(term);
      if (ok && mode === 'free') ok = /free|freemium/i.test(price);
      if (ok && mode === 'api') ok = api;
      if (ok && mode === 'mcp') ok = mcp;
      card.classList.toggle('hidden', !ok);
      if (ok) shown += 1;
    });
    if (empty) empty.classList.toggle('hidden', shown > 0);
  }

  chips.forEach((chip) => {
    chip.addEventListener('click', () => {
      chips.forEach((c) => c.classList.remove('active'));
      chip.classList.add('active');
      mode = chip.getAttribute('data-filter') || 'all';
      apply();
    });
  });
  if (q) q.addEventListener('input', apply);
})();
