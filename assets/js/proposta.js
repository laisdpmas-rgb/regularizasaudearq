// Marca a visualização só em navegador de verdade: a prévia do link no WhatsApp abre a página, mas não roda isto.
fetch(location.pathname, { method: 'POST', body: new URLSearchParams({ acao: 'vista' }) }).catch(() => {});
// Evita dois envios no clique duplo. O pageshow libera o botão quando a pessoa volta à página.
addEventListener('submit', (e) => { e.submitter.disabled = true; });
addEventListener('pageshow', () => document.querySelectorAll('.aceitar .btn').forEach((b) => { b.disabled = false; }));
