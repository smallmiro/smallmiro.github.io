// Keep the same section when switching between translated chapters.
const languages = document.querySelectorAll('.ml-languages a');
function updateLanguageTargets() {
  for (const link of languages) link.hash = window.location.hash;
}
updateLanguageTargets();
window.addEventListener('hashchange', updateLanguageTargets);

const chapters = document.querySelector('.ble-sidebar details');
if (chapters) {
  const wide = window.matchMedia('(min-width: 901px)');
  const adapt = () => { chapters.open = wide.matches; };
  adapt();
  wide.addEventListener('change', adapt);
}

// Make horizontally scrollable tables and code samples reachable with the keyboard.
const reader = document.querySelector('.ble-article');
if (reader) {
  const panels = reader.querySelectorAll('.table-wrap, pre, .diagram');
  new ResizeObserver(() => {
    for (const panel of panels) {
      if (panel.scrollWidth > panel.clientWidth) panel.tabIndex = 0;
      else panel.removeAttribute('tabindex');
    }
  }).observe(reader);
}

const finder = document.querySelector('.ble-finder');
if (finder) {
  const search = finder.querySelector('input');
  const output = finder.querySelector('output');
  const list = finder.querySelector('details');
  const items = [...list.querySelectorAll('li')];
  finder.querySelector('.ble-search').hidden = false;

  search.addEventListener('input', () => {
    const query = search.value.trim().toLowerCase();
    let matches = 0;
    for (const item of items) {
      item.hidden = !item.textContent.toLowerCase().includes(query);
      if (!item.hidden) matches++;
    }
    list.open = Boolean(query && matches);
    list.hidden = Boolean(query && !matches);
    output.textContent = matches ? finder.dataset.matches + ' · ' + matches : finder.dataset.empty;
    if (!query) output.textContent = '';
  });
}
