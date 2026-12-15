// Keep every section readable in document order without scripts or in print.
const reader = document.querySelector('.lab-reader');
const article = reader.querySelector('.lab-content');
const index = reader.querySelector('.lab-index');
const links = [...index.querySelectorAll('a')];
const pages = links.map(link => document.getElementById(link.hash.slice(1)));
const controls = article.querySelector('.page-turn');
const [back, next] = controls.querySelectorAll('a');

const onward = reader.querySelector('.pager a:last-child');
const jump = document.createElement('select');
jump.setAttribute('aria-label', 'Jump to a lab page');
for (const phase of index.querySelectorAll('[data-phase]')) {
  const group = document.createElement('optgroup');
  group.label = phase.dataset.phase;
  for (const link of phase.querySelectorAll('a')) {
    group.append(new Option(link.textContent, link.hash));
  }
  jump.append(group);
}
jump.addEventListener('change', () => { location.hash = jump.value; });
index.append(jump);

const foot = document.createElement('nav');
foot.className = 'page-end';
foot.setAttribute('aria-label', 'Continue reading');
article.append(foot);
let current = 0;
// A second navigation row helps after a long example, not on a short page.
function fitContinuation() {
  const page = pages[current];
  foot.hidden = page.id !== 'evidence' && page.offsetHeight < innerHeight * 0.6;
}
const sizeObserver = new ResizeObserver(fitContinuation);
window.addEventListener('resize', fitContinuation);

// A long expression gets its own scroll area; short notation stays in the sentence.
function prepareEquations(page) {
  for (const math of page.querySelectorAll('math')) {
    if (math.closest('.formula-line')) continue;
    const line = document.createElement('span');
    line.className = 'formula-line';
    if (math.getAttribute('display') === 'block') line.classList.add('display-formula');
    math.before(line);
    line.append(math);
    equationObserver.observe(line);
  }
}

const equationObserver = new ResizeObserver(entries => {
  for (const {target: line} of entries) {
    if (!line.clientWidth) continue;
    const wide = line.scrollWidth > line.clientWidth + 1;
    line.classList.toggle('wide-formula', wide);
    if (wide) {
      line.tabIndex = 0;
      line.setAttribute('role', 'region');
      line.setAttribute('aria-label', 'Equation, scroll horizontally to read');
    } else {
      for (const name of ['role', 'aria-label', 'tabindex']) line.removeAttribute(name);
    }
  }
});

const calculation = article.querySelector('#calculation-source');
const lineNumber = Number(article.querySelector('.calc-path')?.dataset.line);
let selectedLine;
if (calculation && lineNumber) {
  const gutter = calculation.querySelector('.line-numbers');
  const lines = gutter.textContent.split('\n');
  selectedLine = document.createElement('mark');
  selectedLine.textContent = lines[lineNumber - 1];
  const prefix = lines.slice(0, lineNumber - 1).join('\n');
  const suffix = lines.slice(lineNumber).join('\n');
  gutter.replaceChildren(prefix ? prefix + '\n' : '', selectedLine, suffix ? '\n' + suffix : '');
}

function turnPage(event) {
  const target = document.getElementById(location.hash.slice(1));
  current = Math.max(0, pages.findIndex(page => page.contains(target)));
  const page = pages[current];
  sizeObserver.disconnect();
  prepareEquations(page);
  sizeObserver.observe(page);
  pages.forEach((section, i) => {
    section.classList.toggle('off-page', i !== current);
    if (i === current) links[i].setAttribute('aria-current', 'page');
    else links[i].removeAttribute('aria-current');
  });
  jump.selectedIndex = current;
  const active = links[current];
  const rail = index.closest('.lab-rail');
  if (rail.scrollHeight > rail.clientHeight && active.offsetWidth) {
    const bounds = rail.getBoundingClientRect();
    const row = active.getBoundingClientRect();
    if (row.bottom > bounds.bottom || row.top < bounds.top) {
      rail.scrollTop += row.top - bounds.top - rail.clientHeight / 2;
    }
  }

  const previous = links[current - 1];
  const following = links[current + 1];
  if (previous) back.href = previous.href;
  else back.removeAttribute('href');
  next.href = (following || onward).href;
  next.textContent = following ? 'Next →' : onward.textContent;
  const phase = active.closest('[data-phase]');
  const steps = [...phase.querySelectorAll('a')];
  controls.querySelector('span').textContent = `${phase.dataset.phase} · ${steps.indexOf(active) + 1}/${steps.length}`;
  const continuation = next.cloneNode(true);
  if (following) continuation.textContent = `Next: ${following.textContent} →`;
  foot.replaceChildren(continuation);
  if (page.id === 'evidence' && following) {
    continuation.textContent = `Optional: ${following.textContent} →`;
    foot.append(onward.cloneNode(true));
  }
  fitContinuation();

  if (target && target !== page && page.contains(target)) {
    for (let node = target; node !== page; node = node.parentElement) {
      if (node.matches('details')) node.open = true;
    }
    if (target === calculation && selectedLine) {
      calculation.querySelector('pre').scrollLeft = 0;
      selectedLine.scrollIntoView({block: 'center'});
    } else target.scrollIntoView();
  } else {
    if (event || target) {
      page.tabIndex = -1;
      page.focus({preventScroll: true});
    }
    window.scrollTo(0, 0);
  }
}

// Leave arrow keys to form controls and horizontally scrolling source or tables.
document.addEventListener('keydown', event => {
  if (event.defaultPrevented || event.altKey || event.metaKey || event.ctrlKey ||
      event.shiftKey || event.target.isContentEditable ||
      event.target.closest('input, textarea, select, button, summary, pre, .scroll, .plot-area, math, .formula-line')) return;
  const step = event.key === 'ArrowRight' ? 1 : event.key === 'ArrowLeft' ? -1 : 0;
  if (step && links[current + step]) {
    event.preventDefault();
    location.hash = links[current + step].hash;
  }
});
controls.hidden = false;
reader.classList.add('paginated');
window.addEventListener('hashchange', turnPage);
turnPage();
// Enhance the static evidence only after navigation works. Print retains every view.
function chartChoice(names, label, apply) {
  const wrap = document.createElement('label');
  wrap.className = 'chart-choice';
  const select = document.createElement('select');
  names.forEach(name => select.add(new Option(name)));
  select.addEventListener('change', () => apply(select.selectedIndex));
  wrap.append(label, select);
  return wrap;
}

function enableViews(section) {
  const figures = [...section.querySelectorAll('.case-chart')];
  if (figures.length < 2) return;
  const names = figures.map(fig => fig.dataset.tab);
  let currentView = 0;
  function choose(i) {
    const from = figures[currentView];
    const to = figures[i];
    figures.forEach((fig, j) => fig.classList.toggle('inactive-chart', i !== j));
    currentView = i;
    // Match dates, not row numbers: some views omit the opening purchase.
    const slider = to.querySelector('input[type=range]');
    const date = from.querySelector('.chart-readout b')?.textContent;
    if (!slider || !date || from.querySelector('th').textContent !== to.querySelector('th').textContent) return;
    const row = [...to.querySelectorAll('tbody tr')].findIndex(tr => tr.cells[0].textContent === date);
    if (row >= 0) {
      slider.value = row;
      slider.dispatchEvent(new Event('input'));
    }
  }
  figures.slice(1).forEach(fig => fig.parentElement.replaceWith(fig));
  figures[0].before(chartChoice(names, 'View', choose));
  choose(0);
}

function focusBars(panel) {
  const series = panel.querySelectorAll('li:first-child .bar-line span');
  if (series.length < 2) return;
  const names = ['All measures', ...Array.from(series, label => label.textContent)];
  panel.prepend(chartChoice(names, 'Show', i => {
    panel.querySelectorAll('.bar-line').forEach(line => {
      line.classList.toggle('inactive-measure', i > 0 && Number(line.dataset.series) !== i - 1);
    });
  }));
}

function inspectSeries(fig) {
  const table = fig.querySelector('table');
  const rows = table.tBodies[0].rows;
  if (rows.length < 2) return;
  const canvas = fig.querySelector('.plot-canvas');
  // Read geometry only, never insert SVG markup or infer prices from pixels.
  const svg = new DOMParser().parseFromString(atob(canvas.firstElementChild.src.split(',')[1]), 'image/svg+xml');
  const plot = svg.querySelector('clipPath rect');
  if (!plot) return;
  const width = svg.documentElement.viewBox.baseVal.width;
  const start = Number(plot.getAttribute('x')) / width;
  const span = Number(plot.getAttribute('width')) / width;
  const line = document.createElement('i');
  line.className = 'chart-cursor';
  const range = document.createElement('input');
  range.type = 'range';
  range.min = 0;
  range.max = rows.length - 1;
  range.setAttribute('aria-label', 'Inspect observation');
  const readout = document.createElement('div');
  readout.className = 'chart-readout';
  const headers = Array.from(table.tHead.rows[0].cells, cell => cell.textContent);
  const values = headers.map(name => {
    const item = document.createElement('span');
    const value = document.createElement('b');
    item.append(name + ' ', value);
    readout.append(item);
    return value;
  });
  function show(i, follow) {
    range.value = i;
    line.style.left = `${100 * (start + span * (i + .5) / rows.length)}%`;
    values.forEach((value, j) => { value.textContent = rows[i].cells[j].textContent; });
    range.setAttribute('aria-valuetext', values.map(v => v.parentElement.textContent).join(', '));
    if (follow) {
      const area = canvas.parentElement;
      area.scrollLeft = canvas.offsetLeft + line.offsetLeft - area.clientWidth / 2;
    }
  }
  function point(event) {
    const rect = canvas.getBoundingClientRect();
    const fraction = ((event.clientX - rect.left) / rect.width - start) / span;
    show(Math.max(0, Math.min(rows.length - 1, Math.floor(fraction * rows.length))), false);
  }
  canvas.append(line);
  canvas.addEventListener('click', point);
  canvas.addEventListener('pointermove', event => { if (event.pointerType === 'mouse') point(event); });
  range.addEventListener('input', () => show(Number(range.value), true));
  canvas.parentElement.after(range, readout);
  show(0, false);
}

const visual = document.getElementById('visual');
if (visual) {
  enableViews(visual);
  visual.querySelectorAll('.bar-panel').forEach(focusBars);
  const ordered = ['lines', 'listings', 'ohlc', 'events', 'ema_cross', 'split'];
  visual.querySelectorAll('.case-chart').forEach(fig => {
    if (ordered.includes(fig.dataset.kind)) inspectSeries(fig);
  });
}

// Locate the exact reported cell without changing the exported column order.
const focusResult = document.querySelector('#result .result-focus[data-column]');
if (focusResult) {
  const container = focusResult.nextElementSibling;
  const table = container.querySelector('table');
  const column = Number(focusResult.dataset.column) - 1;
  const cell = table.tBodies[0].rows[Number(focusResult.dataset.row) - 1].cells[column];
  const header = table.tHead.rows[0].cells[column];
  cell.classList.add('reported-cell');
  header.classList.add('reported-heading');
  const locate = document.createElement('button');
  locate.type = 'button';
  locate.textContent = 'Find in table';
  locate.addEventListener('click', () => {
    cell.tabIndex = -1;
    cell.focus({preventScroll: true});
    cell.scrollIntoView({block: 'nearest', inline: 'center'});
  });
  focusResult.querySelector('strong').after(locate);
}
