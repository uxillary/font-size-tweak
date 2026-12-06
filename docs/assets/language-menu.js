// Native details/links work without JavaScript; enhance dismissal only.
document.querySelectorAll('.language-menu').forEach(menu => {
  const summary = menu.querySelector('summary');
  const options = menu.querySelector('.language-options');
  menu.classList.add('language-menu--enhanced');
  const place = () => {
    if (!menu.open) return;
    options.style.transform = '';
    options.style.top = '';
    options.style.bottom = '';
    options.style.maxHeight = '';
    const anchor = summary.getBoundingClientRect();
    const below = window.innerHeight - anchor.bottom - 8;
    const above = anchor.top - 8;
    if (options.scrollHeight > below && above > below) {
      options.style.top = 'auto';
      options.style.bottom = 'calc(100% + .35rem)';
      options.style.maxHeight = `${Math.max(44, above)}px`;
    } else {
      options.style.maxHeight = `${Math.max(44, below)}px`;
    }
    const bounds = options.getBoundingClientRect();
    const shift = Math.max(8 - bounds.left, Math.min(0, document.documentElement.clientWidth - 8 - bounds.right));
    options.style.transform = `translateX(${shift}px)`;
  };
  menu.addEventListener('toggle', place);
  summary.addEventListener('click', event => {
    event.preventDefault();
    menu.open = !menu.open;
    place();
  });
  window.addEventListener('resize', () => { menu.open = false; });
  menu.addEventListener('keydown', event => {
    if (event.key !== 'Escape' || !menu.open) return;
    event.preventDefault();
    menu.open = false;
    summary.focus({ preventScroll: true });
  });
  menu.addEventListener('focusout', event => {
    if (!menu.contains(event.relatedTarget)) menu.open = false;
  });
  document.addEventListener('click', event => {
    if (!menu.contains(event.target)) menu.open = false;
  });
});
