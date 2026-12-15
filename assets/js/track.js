// Medição: GA4, Google Ads e Pixel da Meta carregados só depois do aceite de cookies. Sem aceite, nada é enviado ao Google nem à Meta.
// Abrir o WhatsApp mede o clique, não um lead recebido.
(function () {
  var cfg = window.RS_CONFIG || {}, KEY = 'rs_consent';
  window.dataLayer = window.dataLayer || [];
  var pageId = document.documentElement.getAttribute('data-page') || 'home', ga = false, meta = false;
  var GA = /^G-[A-Z0-9]+$/.test(cfg.gaId || ''), ADS = /^AW-[0-9]+$/.test(cfg.adsId || ''), PIXEL = /^[0-9]{5,20}$/.test(cfg.metaPixelId || '');

  function stored() { try { return localStorage.getItem(KEY); } catch (e) { return null; } }
  function store(v) { try { localStorage.setItem(KEY, v); } catch (e) {} }

  // Origem do anúncio: guarda utm_* e gclid da URL (só nesta sessão) e devolve uma linha para o fim da mensagem do WhatsApp.
  var OK = /^[A-Za-z0-9_.~%+\-]{1,100}$/;
  (function () {
    var q = new URLSearchParams(location.search), o = {};
    ['utm_source', 'utm_medium', 'utm_campaign', 'gclid'].forEach(function (k) { var v = q.get(k); if (v && OK.test(v)) o[k] = v; });
    if (Object.keys(o).length) { try { sessionStorage.setItem('rs_origem', JSON.stringify(o)); } catch (e) {} }
  })();
  window.rsOrigem = function () {
    var o = {}; try { o = JSON.parse(sessionStorage.getItem('rs_origem') || '{}'); } catch (e) {}
    var campanha = [o.utm_source, o.utm_medium, o.utm_campaign].filter(Boolean).join(' / '), it = [];
    if (campanha) it.push(campanha); if (o.gclid) it.push('gclid ' + o.gclid);
    return it.length ? '\n\nOrigem: ' + it.join(' | ') : '';
  };

  function track(name, params) {
    var p = Object.assign({ page_id: pageId }, params || {});
    if (ga && GA) window.gtag('event', name, p);
    if (name !== 'click_whatsapp') return;
    // Conversões secundárias: o clique abre o WhatsApp, não garante lead. A primária é o lead real, importado pelo gclid (tools/medicao/).
    var form = p.cta_location === 'formulario', label = form ? cfg.adsLabelForm : cfg.adsLabelWhatsapp;
    if (ga && ADS && label) window.gtag('event', 'conversion', { send_to: cfg.adsId + '/' + label });
    if (meta) window.fbq('track', form ? 'Lead' : 'Contact');
  }

  window.rsTrack = track;

  function loadMeta() {
    if (meta || !PIXEL) return;
    meta = true;
    // Snippet padrão do Pixel da Meta, reduzido: fila até o fbevents.js carregar.
    var f = window.fbq = function () { f.callMethod ? f.callMethod.apply(f, arguments) : f.queue.push(arguments); };
    if (!window._fbq) window._fbq = f; f.push = f; f.loaded = true; f.version = '2.0'; f.queue = [];
    var s = document.createElement('script'); s.async = true; s.src = 'https://connect.facebook.net/en_US/fbevents.js';
    document.head.appendChild(s);
    window.fbq('init', cfg.metaPixelId); window.fbq('track', 'PageView');
  }

  function loadGA() {
    loadMeta();
    if (ga || !(GA || ADS)) return;
    ga = true;
    window.gtag = function () { window.dataLayer.push(arguments); };
    var s = document.createElement('script'); s.async = true;
    s.src = 'https://www.googletagmanager.com/gtag/js?id=' + (GA ? cfg.gaId : cfg.adsId);
    document.head.appendChild(s);
    // Consent Mode v2: só chega aqui depois do "Aceitar".
    window.gtag('consent', 'default', { ad_storage: 'granted', ad_user_data: 'granted', ad_personalization: 'granted', analytics_storage: 'granted' });
    window.gtag('js', new Date());
    if (ADS) window.gtag('config', cfg.adsId);
    if (!GA) return;
    // page_view enviado de forma explícita (não depende do envio automático da configuração).
    window.gtag('config', cfg.gaId, { send_page_view: false });
    window.gtag('event', 'page_view', { page_title: document.title, page_location: location.href, page_path: location.pathname });
    if (document.documentElement.getAttribute('data-page')) track('page_view_estrategica', { page_path: location.pathname });
  }

  function banner() {
    if (document.querySelector('.consent')) return;
    var b = document.createElement('div');
    b.className = 'consent'; b.setAttribute('role', 'region'); b.setAttribute('aria-label', 'Aviso de cookies');
    var quem = ['o Google Analytics'].slice(GA ? 0 : 1).concat(ADS ? ['o Google Ads'] : [], PIXEL ? ['o Pixel da Meta'] : []);
    quem = quem.length > 1 ? quem.slice(0, -1).join(', ') + ' e ' + quem[quem.length - 1] : quem[0];
    b.innerHTML = '<p>Posso usar ' + quem + ' para medir visitas e cliques' + (ADS || PIXEL ? ' e o resultado dos anúncios' : '') + '? <a href="/privacidade.html">Privacidade</a></p>' +
      '<div class="consent-actions"><button type="button" class="btn btn-accent" data-c="granted">Aceitar</button><button type="button" class="btn btn-outline" data-c="denied">Recusar</button></div>';
    b.addEventListener('click', function (e) {
      var v = e.target.getAttribute && e.target.getAttribute('data-c'); if (!v) return;
      store(v); b.remove(); document.documentElement.style.removeProperty('--consent-h'); if (v === 'granted') loadGA(); else if (ga || meta) location.reload(); // tags já carregadas: recarrega sem elas
    });
    document.body.insertBefore(b, document.body.firstChild);
    // shortcut: altura medida uma vez, sem reagir a giro de tela; trocar por ResizeObserver se o aviso mudar de tamanho.
    document.documentElement.style.setProperty('--consent-h', (b.offsetHeight + 12) + 'px');
  }

  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a.whatsapp-link'); if (!a) return;
    var loc = a.getAttribute('data-cta-location') || '', label = (a.textContent || '').trim().slice(0, 60); // cta_label: permite comparar "Orçamento" x "Diagnóstico" no GA4
    var svc = a.getAttribute('data-service-type') || '', sp = svc ? { cta_location: loc, cta_label: label, service_type: svc } : { cta_location: loc, cta_label: label };
    track('click_whatsapp', sp); // evento genérico (já usado como conversão no GA4)
    // Evento por serviço, para segmentar PBA x diagnóstico x exigência x parceria. Sem texto da mensagem nem dados pessoais.
    if (svc && svc !== 'geral') track('whatsapp_' + svc, sp);
    var t = a.getAttribute('data-track'); if (t) track(t, { cta_location: loc, cta_label: label });
  });

  // "Gerenciar cookies" no rodapé: apaga a escolha e mostra o aviso de novo.
  document.addEventListener('click', function (e) {
    if (e.target.closest && e.target.closest('[data-cookies]')) { try { localStorage.removeItem(KEY); } catch (x) {} banner(); }
  });

  var c = stored();
  if (c === 'granted') loadGA(); else if (c !== 'denied' && (GA || ADS || PIXEL)) { if (document.body) banner(); else document.addEventListener('DOMContentLoaded', banner); }
})();
