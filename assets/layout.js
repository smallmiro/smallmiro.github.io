// The native disclosure and all links also work without JavaScript.
for (const menu of document.querySelectorAll('.ml-project-menu')) {
  document.addEventListener('click', (event) => {
    if (!menu.contains(event.target)) menu.open = false;
  });
  menu.addEventListener('keydown', (event) => {
    if (event.key === 'Escape' && menu.open) {
      menu.open = false;
      menu.querySelector('summary').focus();
    }
  });
  menu.addEventListener('focusout', (event) => {
    if (event.relatedTarget && !menu.contains(event.relatedTarget)) menu.open = false;
  });
}

document.querySelector('.ml-grid#projects')?.addEventListener('click', (event) => {
  const project = event.target.closest('a[href]')?.closest('[data-project]');
  if (project && typeof window.gtag === 'function') {
    window.gtag('event', 'select_content', {
      content_type: 'project',
      content_id: project.dataset.project,
      content_group: 'home',
      site_language: document.documentElement.lang,
    });
  }
});
