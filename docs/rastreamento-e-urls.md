# Rastreamento, testes e URLs — landing PBA (dez/2026)

## Situação encontrada
- Site estático (HTML/CSS/JS), Netlify (`netlify.toml`, publish `.`). Home escrita à mão em `index.html`; páginas internas geradas por `tools/gerar-paginas.py`.
- GA4 `G-7QE7Z10LSD` já carregado via gtag, só após aceite de cookies (`assets/js/track.js`). **Não há GTM nem tag do Google Ads.** Nenhum ID novo foi inventado.
- WhatsApp: número único em `assets/js/config.js` (5537998287505), mantido.

## Eventos (GA4, só com cookies aceitos)
| Evento | Quando | Parâmetros |
|---|---|---|
| `click_whatsapp` | todo clique em link WhatsApp (já existia; mantido p/ conversões atuais) | `cta_location`, `cta_label`, `service_type`, `page_id` |
| `whatsapp_pba` / `whatsapp_diagnostico` / `whatsapp_exigencia` / `whatsapp_arquiteto` | mesmo clique, por serviço (`data-service-type`) | idem |
| `form_submit` | formulário válido, ao abrir o WhatsApp | `cta_location=formulario`, `service_type` |
| `phone_click` | **não implementado**: o site não tem link `tel:`. Se criar, usar `rsTrack('phone_click')` | — |

Nenhum telefone, nome, e-mail ou texto de mensagem é enviado. Clique no WhatsApp ≠ lead qualificado: `form_submit` também significa só "abriu o WhatsApp". Lead real = mensagem recebida; importar no Google Ads depois, offline, pelo `gclid` que vai na mensagem.

## Como testar
1. GA4 → Admin → DebugView. Abra a página com `?debug_mode=1`... ou use a extensão Tag Assistant (tagassistant.google.com → conectar ao site). Aceite os cookies no banner.
2. Clique em cada botão: devem aparecer `click_whatsapp` + `whatsapp_<serviço>` (um de cada, sem repetição). Envie o formulário: `form_submit` + `click_whatsapp`.
3. GTM: só se for instalado (falta o ID `GTM-XXXX`). Os eventos já passam por `window.dataLayer` (gtag empurra para lá); criar gatilhos "Evento personalizado" com os nomes acima. Não instalar GTM **e** gtag.js duplicando `page_view`.
4. Google Ads: criar conversão a partir do evento GA4 `whatsapp_pba` (e `form_submit`); nunca `page_view`.

## Pendências da proprietária
ID do GTM/Google Ads (se quiser), acesso ao Search Console e Google Ads, fotos de plantas/pranchas liberadas, confirmação do desconto do diagnóstico no PBA (texto usa "poderá ser descontado conforme a proposta").

## Recomendação por URL
| URL | Ação | Motivo |
|---|---|---|
| `/projeto-basico-de-arquitetura-pba/` | Manter, rever | Canibaliza a home, que agora mira "projeto PBA". Diferenciar o title/H1 (guia explicativo) ou canonical só se forem redundantes. |
| `/laudo-tecnico-de-avaliacao-lta-sao-paulo/` | Corrigir | LTA não está na lista de serviços confirmados; confirmar escopo com a Laís antes de manter no rodapé/sitemap. Não redirecionar sem decisão. |
| `/projeto-arquitetonico-vigilancia-sanitaria-mg/` | Manter | Serviço é remoto nacional; página regional útil. |
| `/projeto-vigilancia-sanitaria-consultorio-odontologico/` | Manter | Segmento citado no público-alvo. |
| `/projeto-vigilancia-sanitaria-clinica-estetica/` | Manter | Idem. |
| `/parceria-tecnica-para-arquitetos/` | Manter | Público secundário. |
| `/pba/odontologia/`, `/exigencia-vigilancia-sanitaria/` | Manter noindex | Páginas de anúncio. |

## Google Ads (cadastro posterior)
Palavras-chave e negativas conforme briefing; o site não as contém. Não negativar "o que é" indiscriminadamente se a campanha ampla for usada.

Observação: nas páginas internas, `data-service-type` é definido em `SERVICO` (`tools/gerar-paginas.py`). A página LTA SP usa `geral` (só `click_whatsapp`), porque o escopo comercial do LTA ainda não foi confirmado.
