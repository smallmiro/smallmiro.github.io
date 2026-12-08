// Each terminal keeps its complete, selectable transcript in the document.
const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');

for (const terminal of document.querySelectorAll('.cd-terminal')) {
  const screen = terminal.querySelector('.cd-screen');
  const transcript = screen.querySelector('.cd-log');
  const control = terminal.querySelector('button');
  const sourceLines = [...transcript.querySelectorAll('code')].map(code => code.textContent);
  let overlay, rows, timer;
  let line = 0;
  let characters = 0;
  let playing = false;

  function finish() {
    clearTimeout(timer);
    playing = false;
    overlay?.remove();
    overlay = null;
    screen.classList.remove('is-animating');
    control.textContent = control.dataset.replay;
  }

  function advance() {
    const row = rows[line];
    row.style.visibility = 'visible';
    const typed = row.matches('.cd-input, .cd-cmd');
    characters = Math.min(sourceLines[line].length, characters + (typed ? 3 : 8));
    row.querySelector('code').textContent = sourceLines[line].slice(0, characters);
    if (characters < sourceLines[line].length) {
      timer = setTimeout(advance, 40);
    } else if (++line < rows.length) {
      characters = 0;
      timer = setTimeout(advance, 420);
    } else {
      finish();
    }
  }

  function play() {
    if (!overlay) {
      overlay = transcript.cloneNode(true);
      overlay.classList.add('cd-overlay');
      overlay.setAttribute('aria-hidden', 'true');
      rows = [...overlay.children];
      for (const row of rows) row.style.visibility = 'hidden';
      screen.append(overlay);
      screen.classList.add('is-animating');
      line = 0;
      characters = 0;
    }
    playing = true;
    control.textContent = control.dataset.pause;
    advance();
  }

  const observer = new IntersectionObserver(entries => {
    if (entries.some(entry => entry.isIntersecting)) {
      observer.disconnect();
      if (!reducedMotion.matches) play();
    }
  }, { threshold: 0.25 });
  control.hidden = reducedMotion.matches;
  if (!control.hidden) observer.observe(terminal);

  control.addEventListener('click', () => {
    observer.disconnect();
    if (playing) {
      clearTimeout(timer);
      playing = false;
      control.textContent = control.dataset.resume;
    } else {
      play();
    }
  });
  reducedMotion.addEventListener('change', () => {
    observer.disconnect();
    finish();
    control.hidden = reducedMotion.matches;
  });
}
