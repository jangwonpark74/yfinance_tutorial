// Section links and the disclosure also work directly from disk without JavaScript.
const index = document.querySelector('.lab-index details');
const links = [...index.querySelectorAll('a[href^="#"]')];
const sections = links.map(link => document.getElementById(link.hash.slice(1)));
const wide = matchMedia('(min-width: 900px)');

function fitIndex() {
  index.open = wide.matches;
}
fitIndex();
wide.addEventListener('change', fitIndex);
index.addEventListener('click', event => {
  if (!wide.matches && event.target.closest('a')) index.open = false;
});

let pending = false;
function markSection() {
  // A short final section can reach the bottom of the page before it reaches the top.
  const atEnd = Math.ceil(scrollY + innerHeight) >= document.documentElement.scrollHeight;
  const threshold = atEnd ? innerHeight : 40;
  let current = 0;
  for (let i = 1; i < sections.length; i++) {
    if (sections[i].getBoundingClientRect().top > threshold) break;
    current = i;
  }
  links.forEach((link, i) => {
    if (i === current) link.setAttribute('aria-current', 'location');
    else link.removeAttribute('aria-current');
  });
  pending = false;
}
function scheduleUpdate() {
  if (!pending) {
    pending = true;
    requestAnimationFrame(markSection);
  }
}
addEventListener('scroll', scheduleUpdate, { passive: true });
addEventListener('resize', scheduleUpdate);
addEventListener('pageshow', scheduleUpdate);
document.addEventListener('toggle', scheduleUpdate, true);
markSection();
