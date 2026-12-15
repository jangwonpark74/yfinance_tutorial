// All lessons and track disclosures work directly from disk without this filter.
const field = document.getElementById('lab-query');
const count = document.getElementById('lab-count');
const stages = document.querySelectorAll('.stage');
const folds = document.querySelectorAll('#lab-directory details');
const archive = document.getElementById('optional-archive');
const clear = document.getElementById('clear-query');
let savedOpen = null;

function filterLabs() {
  const query = field.value.trim().toLowerCase();
  const words = query.split(/\s+/).filter(Boolean);
  if (clear) {
    clear.hidden = !words.length;
    book.classList.toggle('searching', !!words.length);
    directory.hidden = !words.length;
  }
  const lessonNumber = query.match(/^(?:lab\s*)?(\d+)$/);
  if (words.length && !savedOpen) {
    savedOpen = new Set([...folds].filter(track => track.open));
  }
  let matches = 0;
  for (const stage of stages) {
    let stageMatches = 0;
    for (const track of stage.querySelectorAll('.lab-track')) {
      const context = stage.querySelector('h3').textContent + ' ' + track.querySelector('h4, summary span').textContent;
      let trackMatches = 0;
      for (const row of track.querySelectorAll('li')) {
        const text = (context + ' lab ' + row.textContent).toLowerCase().replace(/\s+/g, ' ');
        row.hidden = lessonNumber
          ? Number(row.querySelector('.lab-id').textContent) !== Number(lessonNumber[1])
          : !words.every(word => text.includes(word));
        if (!row.hidden) trackMatches++;
      }
      track.hidden = trackMatches === 0;
      stageMatches += trackMatches;
    }
    stage.hidden = stageMatches === 0;
    matches += stageMatches;
  }
  let archivedMatches = 0;
  for (const row of archive.querySelectorAll('li')) {
    const text = ('lab ' + row.textContent).toLowerCase().replace(/\s+/g, ' ');
    row.hidden = lessonNumber
      ? Number(row.textContent.match(/^\s*(\d+)/)?.[1]) !== Number(lessonNumber[1])
      : !words.every(word => text.includes(word));
    if (!row.hidden) archivedMatches++;
  }
  archive.hidden = words.length > 0 && archivedMatches === 0;
  matches += archivedMatches;
  if (savedOpen) {
    for (const fold of folds) {
      fold.open = words.length ? !fold.closest('[hidden]') : savedOpen.has(fold);
    }
    if (!words.length) savedOpen = null;
  }
  count.textContent = !words.length ? '' : matches === 0 ? 'No matching labs. Try a different number, topic or API.' :
    matches + (matches === 1 ? ' matching lab' : ' matching labs');
}

const navigation = document.querySelector('.academy-nav');
const views = document.querySelectorAll('.academy > .view');

function resetFilter() {
  field.value = '';
  filterLabs();
}

const book = document.getElementById('course');
const directory = document.getElementById('lab-directory');
let currentPage = null;

function turnTo(target) {
  const chapter = target?.closest('.stage, #optional-archive');
  const previous = currentPage;
  currentPage = chapter && (target.closest('.lab-track') || chapter.querySelector('.lab-track'));
  resetFilter();
  directory.hidden = !chapter;
  book.classList.toggle('reading', !!chapter);
  if (chapter) {
    for (const item of directory.children) item.hidden = item !== chapter;
    for (const page of chapter.querySelectorAll('.lab-track')) page.hidden = page !== currentPage;
    for (const link of chapter.querySelectorAll('.topic-list a')) {
      if (link.hash === '#' + currentPage.id) link.setAttribute('aria-current', 'page');
      else link.removeAttribute('aria-current');
    }
    const heading = chapter.querySelector('.lab-track:not([hidden]) h4, h2');
    heading.focus({preventScroll: true});
  } else if (previous) {
    const id = previous.closest('.stage').id;
    document.querySelector(`#chapter-list a[href="#${id}"]`).focus({preventScroll: true});
  }
  window.scrollTo(0, 0);
}

function revealSection() {
  const target = document.getElementById(location.hash.slice(1));
  if (navigation) {
    const active = target?.closest('.view') || book;
    for (const view of views) view.hidden = view !== active;
    for (const link of navigation.querySelectorAll('a')) {
      if (active.contains(document.getElementById(link.hash.slice(1)))) {
        link.setAttribute('aria-current', 'page');
      } else link.removeAttribute('aria-current');
    }
    if (active === book) turnTo(target);
    else if (target.matches('details')) {
      target.open = true;
      target.scrollIntoView();
    } else window.scrollTo(0, 0);
    return;
  }
  // The standalone student workbook retains its native track disclosures.
  const section = target?.closest('.stage, .lab-track, #optional-archive');
  if (!section) return;
  if (field.value) resetFilter();
  if (section.matches('.lab-track')) section.open = true;
  section.scrollIntoView();
}

if (navigation) {
  document.addEventListener('keydown', event => {
    if (!currentPage || book.hidden || event.defaultPrevented || event.altKey ||
        event.ctrlKey || event.metaKey || event.shiftKey || event.target.isContentEditable ||
        event.target.closest('input, textarea, select')) return;
    const rel = {ArrowLeft: 'prev', ArrowRight: 'next'}[event.key];
    if (!rel) return;
    const link = currentPage.querySelector(`a[rel="${rel}"]`);
    if (link) {
      event.preventDefault();
      link.click();
    }
  });
}

field.closest('.lab-search').hidden = false;
field.addEventListener('input', filterLabs);
clear?.addEventListener('click', () => {
  resetFilter();
  field.focus();
});
window.addEventListener('hashchange', revealSection);
document.querySelector('.route')?.addEventListener('click', event => {
  const anchor = event.target.closest('a');
  if (anchor && anchor.hash === location.hash) revealSection();
});
revealSection();
