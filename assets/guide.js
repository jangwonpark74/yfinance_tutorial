// All lessons and track disclosures work directly from disk without this filter.
const field = document.getElementById('lab-query');
const count = document.getElementById('lab-count');
const stages = document.querySelectorAll('.stage');
const tracks = document.querySelectorAll('.lab-track');
const archive = document.getElementById('optional-archive');
let savedOpen = null;

function filterLabs() {
  const query = field.value.trim().toLowerCase();
  const words = query.split(/\s+/).filter(Boolean);
  const lessonNumber = query.match(/^(?:lab\s*)?(\d+)$/);
  if (words.length && !savedOpen) {
    savedOpen = new Set([...tracks].filter(track => track.open));
  }
  let matches = 0;
  for (const stage of stages) {
    let stageMatches = 0;
    for (const track of stage.querySelectorAll('.lab-track')) {
      const context = stage.querySelector('h3').textContent + ' ' + track.querySelector('summary span').textContent;
      let trackMatches = 0;
      for (const row of track.querySelectorAll('li')) {
        const text = (context + ' lab ' + row.textContent).toLowerCase().replace(/\s+/g, ' ');
        row.hidden = lessonNumber
          ? Number(row.querySelector('.lab-id').textContent) !== Number(lessonNumber[1])
          : !words.every(word => text.includes(word));
        if (!row.hidden) trackMatches++;
      }
      track.hidden = trackMatches === 0;
      if (words.length) track.open = trackMatches > 0;
      else if (savedOpen) track.open = savedOpen.has(track);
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
  if (!words.length) savedOpen = null;
  count.textContent = !words.length ? '' : matches === 0 ? 'No matching labs. Try a different number, topic or API.' :
    matches + (matches === 1 ? ' matching lab' : ' matching labs');
}

function revealSection() {
  const target = document.getElementById(location.hash.slice(1));
  const section = target?.closest('.stage, .lab-track, #optional-archive');
  if (!section) return;
  if (field.value) {
    field.value = '';
    filterLabs();
  }
  if (section.matches('.lab-track')) section.open = true;
  section.scrollIntoView();
}

field.closest('.lab-search').hidden = false;
field.addEventListener('input', filterLabs);
window.addEventListener('hashchange', revealSection);
document.querySelector('.route').addEventListener('click', event => {
  const anchor = event.target.closest('a');
  if (anchor && anchor.hash === location.hash) revealSection();
});
revealSection();
