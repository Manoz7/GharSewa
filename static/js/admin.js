document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('[data-filter]').forEach(input => {
    const panel = input.closest('.admin-card');
    const rows = [...panel.querySelectorAll('[data-record]')];
    const empty = panel.querySelector('[data-no-results]');
    input.addEventListener('input', () => {
      const query = input.value.trim().toLowerCase();
      rows.forEach(row => { row.hidden = !row.textContent.toLowerCase().includes(query); });
      if (empty) empty.hidden = !rows.length || rows.some(row => !row.hidden);
    });
  });
  document.addEventListener('click', event => {
    const link = event.target.closest('a[data-confirm]');
    if (link && !window.confirm(link.dataset.confirm)) event.preventDefault();
  });
});