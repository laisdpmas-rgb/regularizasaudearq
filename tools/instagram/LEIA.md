# Instagram (Fase 5)

- `gerar.py` guarda os textos e confere os limites: nome até 30 caracteres, bio até 150, legenda até 2.200, até 5 hashtags, até 180 caracteres por slide e nenhum termo proibido ("garantia de", "aprovação em", "100%", "grátis"…).
- Rode `python3 tools/instagram/gerar.py` para gerar o `plano.md`. Se algum texto passar do limite, o script falha e não gera nada.
- Os fatos vêm das páginas `/rdc-1002-2025-consultorio-odontologico/` e `/pba/odontologia/`. Se acrescentar um fato novo, confira o artigo na norma antes de publicar.

## Antes de publicar (CONFIRMAR)

- **Arroba:** mantive a atual, que não está no repositório. Se trocar, use algo com "lais" e "arquitetura" ou "saude".
- **P3:** o nome exato do curso, igual ao do certificado, como no site.
- **P3 e capas:** a foto precisa ser real da Laís. Não use banco de imagem como se fosse ela.
- **Botão do WhatsApp:** com o mesmo número do site (`assets/js/config.js`).
- **Plantas e esquemas:** só esquema desenhado com a etiqueta "esquema ilustrativo". Nunca use planta de cliente sem autorização, nem planta fictícia apresentada como projeto real.

## Gravação dos Reels

- Fale com o roteiro como guia, não decorado. O texto na tela fica curto e repete só o número ou a medida.
- **R2:** use uma bancada real (a sua ou um móvel qualquer) e uma trena. Não mostre consultório de cliente sem autorização.
- Use legenda automática do próprio Instagram, porque muita gente assiste sem som.

## Medir (para a Fase 6)

- Toda semana, anote de cada post: alcance, salvamentos, compartilhamentos e conversas iniciadas no WhatsApp.
- O link da bio leva `utm_source=instagram`, então a mensagem do WhatsApp chega com a origem e entra no `tools/medicao/controle-de-leads.csv`.
- Na Fase 6, os 2 ou 3 posts com mais salvamentos e conversas viram os criativos dos anúncios da Meta.
