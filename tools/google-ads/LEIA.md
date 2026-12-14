# Google Ads: campanha "Odontologia - PBA"

Pasta não publicada (`_redirects` bloqueia `/tools/*`). Textos e palavras-chave ficam em `gerar.py`. Depois de editar, rode `python3 tools/google-ads/gerar.py`: ele confere os limites (título 30, descrição 90, caminho 15) e termos proibidos ("garantia", prazo em dias, "100%", "grátis"), e gera os CSVs e o `textos.md`.

## Importar no Google Ads Editor

Conta > Importar > De arquivo. Importe um CSV por vez, na ordem: `1-campanha.csv`, `2-grupos.csv`, `3-palavras-chave.csv`, `4-anuncios.csv`. Tudo entra **pausado**. Revise antes de publicar.

O que é preciso preencher no Editor, porque depende de você:

1. **Orçamento diário.** Fica vazio no arquivo, e o Editor mostra erro até ser preenchido.
2. **Locais.** A sugestão da auditoria é começar por MG, onde você conhece a rotina da Vigilância, e abrir outros estados com dados. Use a opção "Presença: pessoas que estão nos locais segmentados".
3. **Programação** dos anúncios, só se for usar a extensão de chamada (no horário em que você atende).

## Estratégia de lance

Começa em **Maximizar cliques**, com limite de CPC, porque a conta ainda não tem conversões. Mude para **Maximizar conversões** quando a importação offline (ver `tools/medicao/LEIA.md`) tiver juntado algumas dezenas de contratos. As conversões de clique no WhatsApp são secundárias e não devem guiar o lance.

## Grupos e página de destino

| Grupo | URL final | Título que a página mostra |
|---|---|---|
| G1 PBA odontologia | `/pba/odontologia/` | Projeto do consultório odontológico para a Vigilância Sanitária, já pela RDC 1002/2025 |
| G2 Vigilância odontologia | `/pba/odontologia/` | igual ao G1 |
| G3 RDC 1002 adequação | `/pba/odontologia/?utm_content=rdc1002` | Seu consultório já está adequado à RDC 1002/2025? |
| G4 Abertura e reforma | `/pba/odontologia/?utm_content=abrir` | Vai abrir, reformar ou mudar o consultório de endereço? A RDC 1002/2025 exige projeto (PBA). |

O sufixo `utm_source=google&utm_medium=cpc&utm_campaign=odonto-pba` vai na campanha. O `gclid` entra sozinho com a codificação automática ligada.

O G3 é o mais informativo (quem pesquisa "rdc 1002" pode só querer ler a norma). Comece com orçamento menor nele.

## Recursos (extensões), criados à mão no Google Ads

- **Sitelinks** (âncoras da página):
  - "A RDC 1002 vale para você?": `/pba/odontologia/#a-rdc-1002-2025-vale-para-o-seu-consultorio`
  - "O que a RDC 1002 pede": `/pba/odontologia/#o-que-a-rdc-1002-2025-pede-na-estrutura-do-consu`
  - "O que está incluído": `/pba/odontologia/#o-que-esta-incluido`
  - "Perguntas frequentes": `/pba/odontologia/#faq`
- **Frases de destaque:** "RRT no CAU", "Protocolo incluído no PBA", "Proposta por escrito", "Atendimento remoto".
- **Snippet estruturado** (Serviços): Diagnóstico técnico, Projeto Básico (PBA), Memorial descritivo, Protocolo na Vigilância.
- **Imagem:** só retrato. A planta anonimizada só entra quando existir e estiver autorizada.

## Rotina das 4 primeiras semanas

- Toda semana: relatório de termos de pesquisa. Negative o que for curso, emprego, decoração ou produto. Mova para palavra-chave o que for bom.
- Não mude mais de uma coisa por vez (título, página, lance) e anote a data da mudança.
- Exigência da Vigilância (genérica) fica para uma campanha separada, que leva para `/exigencia-vigilancia-sanitaria/`.
