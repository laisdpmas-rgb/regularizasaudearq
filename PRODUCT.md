# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users
Principal: donos e gestores de clínicas e consultórios (médicos, dentistas, estética, vacinação, psicologia, multidisciplinares), sem formação em arquitetura, com um problema concreto: exigência da Vigilância Sanitária, abertura ou reforma travada, renovação de licença. Temem multa, atraso e pagar duas vezes. Chegam pelo sintoma (exigência, PBA, licença sanitária), não pelo termo "arquitetura da saúde".
Secundário: arquitetos e designers que recebem um projeto de saúde e precisam de segurança técnica (RDC 50) para assinar, sem refazer a identidade do projeto.

## Product Purpose
Regulariza Saúde, serviço de Laís Abreu Arquitetura: diagnóstico do projeto, elaboração do Projeto Básico de Arquitetura (PBA) e resposta às exigências da Vigilância Sanitária. Atendimento remoto em todo o Brasil. O site existe para levar o visitante ao contato pelo WhatsApp ("Pedir diagnóstico").

## Positioning
Arquiteta com pós-graduação em Arquitetura Hospitalar que aponta o que a norma exige antes de gastar com obra e entrega projeto e documentação que a Vigilância consegue analisar. Fala em primeira pessoa ("eu").

## Operating Context
Normas: RDC 50/2002 (Anvisa), RDC 51/2011, RDC 1002/2025, legislação estadual e municipal, que varia por local. Insumos do cliente: planta, fotos, medidas. Deploy: site estático (HTML/CSS/JS), Netlify; páginas internas geradas por `tools/gerar-paginas.py` e validadas por `tools/checar.py`. O que vai ao ar é montado em `dist/` por `tools/publicar.sh`. Painel de propostas em `/painel/` (Netlify Functions, Database e Identity), testado com `npm test`; textos, preços e clientes ficam só no banco, porque este repositório é público.

## Capabilities and Constraints
Serviços: Diagnóstico Técnico, PBA, resposta a exigências, parceria técnica para arquitetos, LTA/DCFF. Preço e prazo não são publicados: a proposta é feita por escrito depois do diagnóstico. Conformidade: LGPD (consentimento de analytics no site) e normas de publicidade do CAU.

## Brand Commitments
Nome: Regulariza Saúde (alternativo para busca: Regulariza Saúde ARQ). Tom técnico, calmo, preciso, sem hype. Identidade original mantida por decisão da Laís: verde-musgo e terracota, Poppins e Source Sans 3, logo existente. Conversa pelo WhatsApp (37) 99828-7505.

## Evidence on Hand
Só a formação e o registro da Laís: pós-graduação em Arquitetura Hospitalar (Albert Einstein, 2022), CAU A263615-8, e as fontes oficiais citadas nas páginas. Não existem depoimentos, números de clientes, fotos de obras nem plantas liberadas. Uma planta exportada de CAD ou Revit será enviada depois. Nunca inventar nenhum desses itens.

## Product Principles
1. Nunca prometer aprovação nem prazo: quem aprova é a Vigilância Sanitária local.
2. Nunca inventar preço, número, depoimento ou autoridade.
3. Quando a norma varia por local, dizer que varia.
4. Urgência só quando real (multa, interdição, obra parada), descrita sem dramatizar.
5. Explicar siglas (PBA, LTA, DCFF) na primeira menção.

## Accessibility & Inclusion
Contraste mínimo 4,5:1 para texto, foco visível, alvos de toque de 44px, funcionar a 320px e com JavaScript desligado.
