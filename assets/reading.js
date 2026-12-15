// Local-only, scoped to this copy of the course. Ordinary links work without storage.
(() => {
  const glossary = document.querySelector('#glossary');
  if (glossary) {
    const input = glossary.querySelector('input');
    const terms = [...glossary.querySelectorAll('.term-list details')];
    const normalize = text => text.toLowerCase().replace(/\s+/g, ' ').trim();
    const text = terms.map(item => normalize(item.textContent));
    function filter() {
      const words = normalize(input.value).split(' ');
      let total = 0;
      terms.forEach((item, i) => {
        item.hidden = !words.every(word => text[i].includes(word));
        if (!item.hidden) total++;
      });
      glossary.querySelector('[role=status]').textContent = total ? `${total} of ${terms.length} terms` : 'No matches. Try a shorter term.';
    }
    function openStudentIndex() {
      if (location.hash === '#glossary' && glossary.closest('details')) {
        glossary.closest('details').open = true;
        glossary.scrollIntoView();
      }
    }
    input.parentElement.hidden = false;
    input.addEventListener('input', filter);
    filter();
    openStudentIndex();
    window.addEventListener('hashchange', openStudentIndex);
  }

  const lab = document.querySelector('.lab-reader');
  const root = new URL(lab ? '../' : './', location.href);
  const key = `quant-reader:v1:${root.href}`;
  const shelf = document.getElementById('reading-shelf');
  const button = document.createElement('button');
  button.type = 'button';
  button.className = 'save-page';
  function load() {
    let data;
    try { data = JSON.parse(localStorage.getItem(key)); } catch { return {marks: []}; }
    return {last: data?.last, marks: Array.isArray(data?.marks) ? data.marks.filter(m => m?.url) : []};
  }
  function save(data) {
    try { localStorage.setItem(key, JSON.stringify(data)); return true; }
    catch { return false; }
  }
  function visit(toggle = false) {
    const active = lab.querySelector('.lab-index [aria-current]');
    if (!active) return;
    const filename = location.pathname.split('/').pop();
    const url = `lessons/${filename}${active.hash}`;
    const label = `Lab ${filename.split('_')[0]} · ${active.textContent}`;
    const data = load();
    data.last = {url, label};
    let marked = data.marks.some(m => m.url === url);
    if (toggle) {
      if (marked) data.marks = data.marks.filter(m => m.url !== url);
      else data.marks.unshift(data.last);
      marked = !marked;
    }
    if (!save(data)) {
      button.textContent = 'Saving unavailable';
      button.disabled = true;
      return;
    }
    button.setAttribute('aria-pressed', String(marked));
    button.textContent = marked ? 'Bookmarked' : 'Bookmark';
  }
  function showShelf() {
    const data = load();
    shelf.replaceChildren();
    const link = item => {
      if (typeof item?.url !== 'string' || !/^lessons\/\d+_[\w-]+\.html#[\w-]+$/.test(item.url)) return null;
      const anchor = document.createElement('a');
      anchor.href = item.url;
      anchor.textContent = String(item.label);
      return anchor;
    };
    const resume = link(data.last);
    if (resume) {
      resume.prepend('Resume · ');
      shelf.append(resume);
    }
    const saved = data.marks.map(link).filter(Boolean);
    shelf.hidden = !resume && !saved.length;
    if (shelf.hidden) return;
    const details = document.createElement('details');
    const summary = document.createElement('summary');
    summary.textContent = `Bookmarks (${saved.length})`;
    const clear = document.createElement('button');
    clear.type = 'button';
    clear.textContent = 'Clear local reading history and bookmarks';
    clear.addEventListener('click', () => {
      if (confirm('Clear your reading position and bookmarks for this course on this browser?') && save({marks: []})) showShelf();
    });
    details.append(summary, ...saved, clear);
    shelf.append(details);
  }
  if (lab) {
    lab.querySelector('.lab-context').append(button);
    button.addEventListener('click', () => visit(true));
    window.addEventListener('hashchange', () => visit());
    window.addEventListener('pageshow', () => visit());
    visit();
  } else if (shelf) {
    window.addEventListener('storage', showShelf);
    window.addEventListener('pageshow', showShelf);
    showShelf();
  }
})();
