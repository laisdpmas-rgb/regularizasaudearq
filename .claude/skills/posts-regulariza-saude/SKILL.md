---
name: posts-regulariza-saude
description: Cria o conteúdo (roteiro de slides, legenda, CTA e checagem) de posts e carrosséis de Instagram do Regulariza Saúde (@regularizasaudearq), prontos para montar no Canva ou Figma e, quando pedido, convertidos em anúncio para impulsionar com landing page. Use sempre que o usuário pedir post, carrossel, legenda, roteiro de stories ou reels, "faça o post N" do banco, calendário de conteúdo ou versão de anúncio para Instagram do Regulariza Saúde, mesmo sem citar a skill.
---

# Posts do Regulariza Saúde

Público principal: donos e gestores de clínicas e consultórios. Depois: arquitetos que pegam projeto de saúde. A leitora principal tem um problema concreto (exigência da VISA, obra parada, renovação) e quer saber o que fazer, não decorar norma.

## Antes de escrever
1. Leia `anthropic-skills:contexto-regulariza-saude` (tom, regras de honestidade, normas) e o `PRODUCT.md` do repositório. Em caso de conflito com técnica clássica de copy, vale o contexto.
2. Se o pedido citar um número ("post 5"), leia o post em `references/banco-de-posts.md` e desenvolva a partir dele. Se for tema novo, use os pilares: Entender a exigência, Antes da obra, Norma em linguagem simples, Bastidores, Por tipo de clínica, Para arquitetos.
3. Faltando dado do caso (cidade, tipo de serviço, situação), pergunte. Não preencha de memória.

## Regras (existem porque o público é técnico, o risco é regulatório e a Laís assina com registro no CAU)
- Nunca prometer aprovação, prazo ou valor. Quem aprova é a vigilância local. Prometa só o que ela controla: diagnóstico claro, projeto e documentação corretos, resposta às exigências.
- Sem depoimento, número de clientes, foto de obra, "estudo" ou urgência/escassez inventados. Prova aqui é processo, norma citada com número e a formação real (pós em Arquitetura Hospitalar, CAU A263615-8).
- Norma que varia por local: diga que varia. Norma citada com número só depois de conferida (RDC 50/2002, RDC 51/2011, Lei 6.437/1977). O que não souber vira `[CONFERIR]`.
- Explique a sigla na primeira menção (PBA = Projeto Básico de Arquitetura; LTA = Laudo Técnico de Avaliação).
- Sem curiosidade-isca: a informação útil está no próprio slide. Sem exclamação em série, sem "revolucionário".
- Não citar clínica ou cliente reais. Não escrever anúncio de cliente médico que viole a publicidade do CFM/CFO.

## Escrever como pessoa, desde o primeiro rascunho
Texto com cara de IA perde a confiança de quem lê, e aqui o leitor é técnico e desconfiado. Escreva como a Laís explicaria a um cliente em voz alta, em primeira pessoa quando o post for dela.
- Frase com sujeito e verbo. Troque "a realização do levantamento" por "eu levanto as medidas".
- Varie o tamanho das frases. Uma curta no meio de duas médias funciona.
- Prefira o detalhe real a adjetivo: "planta, fotos e medidas" em vez de "uma análise completa e abrangente".
- Evite: "É importante ressaltar", "Em suma", "No mundo atual", "robusto", "abrangente", "inovador", "solução completa", "garanta já".
- Evite o molde "não é X, é Y" e a revelação com dois pontos ("A verdade: ..."). Use no máximo uma vez por carrossel, e só se o ponto for esse.
- Evite listas de três itens por reflexo e travessão em excesso. Máximo de um travessão por legenda.
- Sem emojis como marcador de seção. Hashtags só no fim, no máximo cinco.
- Slide não tem título pomposo: diga a coisa. "O que enviar para o diagnóstico", não "Tudo o que você precisa saber sobre o envio de documentos".
- Releia em voz de fala. Se soar como folder institucional, simplifique.
Isso é qualidade de texto, não truque contra detector de IA. Esses detectores são pouco confiáveis, e o objetivo é o post soar natural e verdadeiro.

## Formato de saída
**Carrossel** (padrão: 6 a 8 slides, 1080x1350, proporção 4:5)
- Slide 1, capa: promessa de informação, não de resultado. Máximo de 10 palavras.
- Slides 2 a N-1: uma ideia por slide, frase curta, no máximo 25 palavras. Título curto, uma linha de apoio.
- Último slide: fecho com a mensagem central e CTA.

**Post estático** (1080x1350): uma frase central e uma linha de apoio.

**Reels e stories**: roteiro por cena, gancho nos 3 primeiros segundos, texto na tela curto.

Entregue sempre, nesta ordem: roteiro slide a slide, legenda, CTA, hashtags (3 a 5), nota "Checar antes de publicar".

**CTA padrão:** "Para pedir um diagnóstico, o link do WhatsApp está na bio." Número do WhatsApp só se a Laís pedir.

## Marca (para o Canva ou Figma)
Cores do site: verde-musgo `#2F3B2E`, terracota `#A9482A` (escura `#8F3C22`), fundo papel `#F3F0E8`, areia `#E4DFD3`, texto `#1F221C`. Fontes: Poppins (títulos) e Source Sans 3 (texto). Logos em `assets/logo/` (versões verde, claro e preto; símbolo R). Contraste mínimo de texto 4,5:1.

## Versão para impulsionar
Quando o pedido for anúncio: reaproveite o post, mas
- uma ideia, um CTA, um destino (landing page do serviço, ver `anthropic-skills:pagina-de-ponte`);
- texto curto: título de até 40 caracteres como ponto de partida, mais legenda de duas a três frases; confira os limites atuais do Meta;
- sem promessa de resultado, sem antes e depois, sem alegação sobre saúde do paciente;
- o que a landing page diz tem de bater com o que o anúncio diz;
- segmentação e orçamento ficam para `anthropic-skills:anuncios-google-meta`. Confira a política atual de anúncios do Meta para serviços de saúde antes de pagar.

## Fechamento
1. Passe o texto por `anthropic-skills:humanizar-texto` (sem cara de IA) e confira de novo a seção "Escrever como pessoa". A humanização não pode apagar um `[CONFERIR]`, uma ressalva ("varia por município") nem um termo técnico.
2. Passe por `anthropic-skills:checagem-de-conformidade` (CAU, LGPD, promessa de aprovação). Só então marque o post como "Conformidade OK".
3. Para montar o visual, use o conector do Canva com o kit de marca do Regulariza Saúde.
Termine dizendo o que ficou `[CONFERIR]`.
