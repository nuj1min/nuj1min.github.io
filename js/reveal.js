(() => {
  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
  if (reducedMotion.matches || !('IntersectionObserver' in window)) return;

  const selectors = [
    '.hero-visual', '.hero-info', '.section-heading', '.case-preview', '.timeline > li',
    '.skills-grid > article', '.contact-inner',
    '.detail-content h2', '.detail-content .lead', '.case-summary', '.scope-grid > article',
    '.screen-grid > figure', '.flow-figure',
    '.case-study', '.result-list',
  ];
  const items = document.querySelectorAll(selectors.join(', '));
  const observer = new IntersectionObserver(entries => {
    for (const { target, isIntersecting } of entries) {
      if (!isIntersecting) continue;
      observer.unobserve(target);
      if (target.matches(':target, :focus-within')) target.removeAttribute('data-reveal');
      else target.dataset.reveal = 'enter';
    }
  }, { rootMargin: '0px 0px -36px 0px' });

  for (const element of items) {
    const bounds = element.getBoundingClientRect();
    if (bounds.bottom <= 0 || element.matches(':target, :focus-within')) continue;
    if (element.closest('.hero') && bounds.top < window.innerHeight - 36) {
      element.classList.add('in-first-view');
    }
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
