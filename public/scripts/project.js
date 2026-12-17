const toggle = document.querySelector('.menu-toggle');
const links = document.querySelector('#project-links');
document.documentElement.classList.add('has-project-js');
document.querySelectorAll('.comparison-panel').forEach(panel => {
  const slider = panel.querySelector('input');
  const before = panel.querySelector('.before-label');
  const after = panel.querySelector('.after-label');
  function reveal() {
    const split = slider.valueAsNumber;
    panel.style.setProperty('--split', split + '%');
    before.hidden = split < 23;
    after.hidden = split > 77;
    slider.setAttribute('aria-valuetext',
      split + '% ' + before.textContent + ', ' + (100 - split) + '% ' + after.textContent);
  }
  slider.addEventListener('input', reveal);
  reveal();
});
function closeMenu(restoreFocus = false) {
  if (restoreFocus && toggle.getAttribute('aria-expanded') === 'true' && links.contains(document.activeElement)) {
    toggle.focus();
  }
  toggle.setAttribute('aria-expanded', 'false');
  links.classList.remove('is-open');
}
toggle.addEventListener('click', () => {
  const open = toggle.getAttribute('aria-expanded') !== 'true';
  toggle.setAttribute('aria-expanded', String(open));
  links.classList.toggle('is-open', open);
});
links.addEventListener('click', event => {
  if (event.target.closest('a')) closeMenu();
});
document.addEventListener('keydown', event => {
  if (event.key === 'Escape') closeMenu(true);
});
document.querySelector('[data-copy]').addEventListener('click', async event => {
  const status = document.querySelector('.copy-status');
  const citation = document.getElementById(event.currentTarget.dataset.copy);
  try {
    await navigator.clipboard.writeText(citation.textContent);
    status.textContent = 'Citation copied.';
  } catch {
    const selection = window.getSelection();
    const range = document.createRange();
    range.selectNodeContents(citation);
    selection.removeAllRanges();
    selection.addRange(range);
    status.textContent = 'Citation selected. Press Ctrl+C or ⌘C to copy.';
  }
});
