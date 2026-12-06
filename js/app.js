(function () {
  function bindSearch(input) {
    if (!input) return;
    const grid = document.getElementById('tool-grid');
    if (!grid) return;
    const cards = Array.from(grid.querySelectorAll('[data-tool]'));
    const empty = document.getElementById('empty');
    const chips = document.querySelectorAll('[data-filter]');
    let mode = 'all';

    function apply() {
      const term = (input.value || '').trim().toLowerCase();
      // sync twin search boxes
      document.querySelectorAll('[data-search-input]').forEach((el) => {
        if (el !== input && el.value !== input.value) el.value = input.value;
      });
      let shown = 0;
      cards.forEach((card) => {
        const hay = card.getAttribute('data-search') || '';
        const price = (card.getAttribute('data-pricing') || '').toLowerCase();
        const api = card.getAttribute('data-api') === '1';
        const mcp = card.getAttribute('data-mcp') === '1';
        let ok = !term || hay.includes(term);
        if (ok && mode === 'free') ok = price === 'free' || price === 'freemium';
        if (ok && mode === 'freemium') ok = price === 'freemium';
        if (ok && mode === 'paid') ok = price === 'paid';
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
    input.addEventListener('input', apply);
  }

  document.querySelectorAll('[data-search-input]').forEach(bindSearch);
})();
