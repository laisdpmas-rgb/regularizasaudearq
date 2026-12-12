// Comportamento das páginas internas: menu, links de WhatsApp (número vem de config.js) e botão flutuante.
(function () {
  var cfg = window.RS_CONFIG || {};
  var toggle = document.getElementById('menuToggle'), nav = document.getElementById('navlinks');
  if (toggle && nav) {
    toggle.addEventListener('click', function () { var o = nav.classList.toggle('open'); toggle.setAttribute('aria-expanded', String(o)); toggle.setAttribute('aria-label', o ? 'Fechar menu' : 'Abrir menu'); toggle.textContent = o ? '× Fechar' : '☰ Menu'; });
    nav.querySelectorAll('a').forEach(function (a) { a.addEventListener('click', function () { nav.classList.remove('open'); toggle.setAttribute('aria-expanded', 'false'); toggle.textContent = '☰ Menu'; }); });
  }
  window.rsWaUrl = function (msg) { return cfg.whatsappNumber ? 'https://wa.me/' + cfg.whatsappNumber + '?text=' + encodeURIComponent(msg + (window.rsOrigem ? window.rsOrigem() : '')) : ''; };
  document.querySelectorAll('.whatsapp-link').forEach(function (l) {
    if (!cfg.whatsappNumber) { l.href = '#avaliacao'; return; }
    l.href = window.rsWaUrl(l.getAttribute('data-message') || '');
    l.target = '_blank'; l.rel = 'noopener noreferrer';
  });
  // Formulários: abre o WhatsApp com a mensagem e deixa no aviso um link de reserva, caso o navegador bloqueie a janela.
  window.rsAbrirWa = function (msg, st) {
    var url = window.rsWaUrl(msg);
    if (!url) { st.className = 'form-status error'; st.textContent = 'Não foi possível preparar o WhatsApp. Use o botão de WhatsApp da página.'; return; }
    window.open(url, '_blank', 'noopener,noreferrer');
    st.className = 'form-status success';
    st.textContent = 'O WhatsApp abre com a sua mensagem preenchida. Confira os dados e toque em Enviar para concluir. Se nada abrir, ';
    var a = document.createElement('a'); a.href = url; a.target = '_blank'; a.rel = 'noopener noreferrer'; a.textContent = 'toque aqui para abrir o WhatsApp'; st.append(a, '.');
  };
  var y = document.getElementById('year'); if (y) y.textContent = new Date().getFullYear();
  var fc = document.querySelector('.floating-cta');
  if (fc && 'IntersectionObserver' in window) {
    var seen = new Set(), io = new IntersectionObserver(function (es) { es.forEach(function (e) { e.isIntersecting ? seen.add(e.target) : seen.delete(e.target); }); fc.classList.toggle('is-hidden', seen.size > 0); });
    document.querySelectorAll('.page-hero, .hero, #contato, #avaliacao, .footer').forEach(function (el) { io.observe(el); });
  }
})();
// Entrada suave ao rolar (IntersectionObserver; sem JS ou com "reduzir movimento" o conteúdo aparece direto).
(function () {
  if (!('IntersectionObserver' in window) || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  // Roda depois da primeira pintura e lê todas as posições antes de escrever, para não forçar reflow (aviso do PageSpeed).
  var setup = function () {
    var els = Array.prototype.slice.call(document.querySelectorAll('.section-head, .problem, .service, .step, .audience, .checklist, .partner, .cta-copy, .about-photo, .about-copy, .faq-list, .form, .prose, .aside-card, .deadline-note'));
    var vh = window.innerHeight, tops = els.map(function (el) { return el.getBoundingClientRect().top; });
    els.forEach(function (el, i) { if (tops[i] > vh) { el.classList.add('reveal'); el.style.setProperty('--d', (i % 4) * 70 + 'ms'); } });
    document.documentElement.classList.add('js-reveal');
    // Quem navega por teclado nunca cai em um bloco ainda invisível.
    document.addEventListener('focusin', function (e) { var r = e.target.closest && e.target.closest('.reveal'); if (r) r.classList.add('in'); });
    var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }); }, { rootMargin: '0px 0px -8% 0px' });
    document.querySelectorAll('.reveal').forEach(function (el) { io.observe(el); });
  };
  (window.requestIdleCallback || function (f) { setTimeout(f, 0); })(setup);
})();
