# Google Ads: campanha "Odontologia - PBA"

Pasta não publicada (`_redirects` bloqueia `/tools/*`). Textos e palavras-chave ficam em `gerar.py`. Depois de editar, rode `python3 tools/google-ads/gerar.py`: ele confere os limites (título 30, descrição 90, caminho 15) e termos proibidos ("garantia", prazo em dias, "100%", "grátis"), e gera os CSVs e o `textos.md`.

## Criar à mão no Google Ads (sem o Editor)

Os textos prontos, com a contagem de caracteres, estão em `textos.md`. Em ads.google.com:

1. **Nova campanha** > objetivo "Leads" (ou "Criar campanha sem orientação") > tipo **Pesquisa**.
2. **Redes:** desmarque "Rede de Display" e "Parceiros de pesquisa".
3. **Locais:** os estados escolhidos, com "Presença: pessoas que estão nos locais segmentados". **Idioma:** português.
4. **Orçamento diário** e lance **Maximizar cliques** com limite de CPC.
5. **Sufixo do URL final** (Configurações adicionais > Opções de URL da campanha): `utm_source=google&utm_medium=cpc&utm_campaign=odonto-pba`.
6. **Um grupo de anúncios por grupo** do `textos.md` (G1 a G4). Para cada um, cole as palavras-chave assim: `[termo]` para exata e `"termo"` para frase.
7. **Anúncio responsivo:** URL final, caminho, os 15 títulos e as 4 descrições do grupo. Fixe o título 1 na posição 1 (ícone de alfinete).
8. **Negativas:** Palavras-chave > Palavras-chave negativas > adicionar à campanha a lista do fim do `textos.md`. Uma palavra: digite como está; mais de uma: entre aspas.
9. Crie os recursos (abaixo) e deixe a campanha **pausada** até instalar a conversão (`tools/medicao/LEIA.md`).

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
