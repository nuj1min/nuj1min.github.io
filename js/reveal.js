(() => {
  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
  if (reducedMotion.matches || !('IntersectionObserver' in window)) return;

  const selectors = [
    '.signal-grid > div', '.section-heading', '.case-preview', '.timeline > li',
    '.skills-grid > article', '.profile-details > div', '.contact-inner',
    '.detail-content h2', '.detail-content .lead', '.case-summary', '.scope-grid > article',
    '.screen-grid > figure', '.flow-figure',
    '.case-study', '.result-list',
  ];
  const items = Array.from(document.querySelectorAll(selectors.join(', ')))
    .filter(element => element.getBoundingClientRect().bottom > 0);
  // On short screens the portrait enters on scroll, after the introduction has played.
  const portrait = document.querySelector('.hero-visual');
  if (portrait && portrait.getBoundingClientRect().top >= window.innerHeight) items.push(portrait);

  const observer = new IntersectionObserver(entries => {
    for (const { target, isIntersecting } of entries) {
      if (!isIntersecting) continue;
      observer.unobserve(target);
      if (target.matches(':target, :focus-within')) target.removeAttribute('data-reveal');
      else target.dataset.reveal = 'enter';
    }
  }, { rootMargin: '0px 0px -64px 0px' });

  for (const element of items) {
    element.dataset.reveal = 'pending';
    observer.observe(element);
  }

  document.addEventListener('focusin', event => {
    const item = event.target.closest('[data-reveal]');
    if (item) {
      observer.unobserve(item);
      item.removeAttribute('data-reveal');
    }
  });
  reducedMotion.addEventListener('change', () => {
    if (reducedMotion.matches) {
      observer.disconnect();
      for (const element of items) element.removeAttribute('data-reveal');
    }
  });
})();
