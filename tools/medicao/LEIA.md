# Medição: do clique no anúncio ao contrato

Esta pasta não é publicada (o `_redirects` bloqueia `/tools/*`).

## 1. O que o site já faz

- Guarda `gclid` e `utm_*` da URL do anúncio durante a visita e acrescenta à mensagem do WhatsApp a linha `Origem: google / cpc / campanha | gclid ...`.
- Só depois do "Aceitar" no aviso de cookies, carrega:
  - GA4 (`gaId`);
  - a tag do Google Ads (`adsId`). Cada clique em WhatsApp envia a conversão `adsLabelWhatsapp`, e o envio do formulário das páginas de anúncio envia `adsLabelForm`;
  - o Pixel da Meta (`metaPixelId`). O clique em WhatsApp envia `Contact`, e o formulário envia `Lead`.
- Com o ID vazio em `assets/js/config.js`, a ferramenta não é carregada.

## 2. Configurar no Google Ads (uma vez, antes de ligar as campanhas)

1. Em Metas > Conversões, crie duas ações do tipo **Site**, com categoria "Contato" e marcadas como **secundárias**: "Clique WhatsApp" e "Formulário WhatsApp". Copie o ID `AW-...` e o rótulo de cada uma para o `config.js`.
2. Crie duas ações do tipo **Importar > Conversões de cliques**, marcadas como **primárias**: "Diagnóstico contratado" e "PBA contratado". Os nomes precisam ser idênticos aos da coluna `Conversion Name` da importação.
3. Confirme que a **codificação automática** (auto-tagging) está ligada. Sem ela, o `gclid` não vem na URL.
4. Vincule o GA4 ao Google Ads.

## 3. Rotina (toda semana)

1. Cada conversa nova no WhatsApp vira uma linha em `controle-de-leads.csv`. Copie o `gclid` da linha "Origem" e o `Ref:` da mensagem.
2. Quando o lead contratar o diagnóstico ou o PBA, preencha `virou_diagnostico`/`virou_pba` (sim/não), a data e o valor.
3. Para cada contratação, acrescente uma linha em `importacao-google-ads.csv`:

   ```
   Cj0KCQ...,Diagnóstico contratado,2027-01-20 14:30:00,1234.56,BRL
   ```

   Hora no formato `aaaa-mm-dd hh:mm:ss`, no fuso de São Paulo, e valor com ponto decimal e sem "R$". O exemplo acima é só formato, não é valor real.
4. Envie o arquivo em Metas > Conversões > Envios. O Google aceita cliques de até 90 dias. Depois de enviar, apague as linhas já importadas e deixe só as duas primeiras.

Contato sem `gclid`, que veio do orgânico ou da Meta, fica só no controle. A Meta é avaliada pela coluna `origem`, a partir das `utm_*` dos anúncios dela.
