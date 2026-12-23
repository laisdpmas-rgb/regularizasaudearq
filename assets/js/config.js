// Configuração central do site.
window.RS_CONFIG = {
  // WhatsApp: formato internacional, apenas dígitos.
  whatsappNumber: '5537998287505',
  // Google Analytics 4 (ID de medição). Vazio = nada é carregado. Só carrega depois que o visitante aceita os cookies.
  gaId: 'G-7QE7Z10LSD',
  // Google Ads: ID da conta (AW-...) e rótulos das duas conversões secundárias. Vazio = nada é carregado. Também só depois do aceite.
  adsId: '',
  adsLabelWhatsapp: '', // clique em qualquer botão de WhatsApp
  adsLabelForm: '',     // envio do formulário das páginas de anúncio
  // Meta (Facebook/Instagram): ID do Pixel, só dígitos. Vazio = nada é carregado. Também só depois do aceite.
  metaPixelId: ''
};
// Os e-mails de convite e de nova senha do painel sempre apontam para a página inicial: leva o link ao painel.
if (/^#(invite|recovery|confirmation|email_change)_token=/.test(location.hash)) location.replace('/painel/' + location.hash);
