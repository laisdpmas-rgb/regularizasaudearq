#!/usr/bin/env python3
"""Gera as páginas estratégicas (uma pasta com index.html por página) a partir do conteúdo abaixo.

Uso (na raiz do repositório):  python3 tools/gerar-paginas.py
O número de WhatsApp vem de assets/js/config.js (única fonte). Nada aqui é publicado por si só.
"""
import json, re, unicodedata
from html import escape
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
SITE = 'https://regularizasaudearq.com.br'
WA = re.search(r"whatsappNumber:\s*'(\d+)'", (ROOT / 'assets/js/config.js').read_text(encoding='utf-8')).group(1)
REVISADO = 'novembro de 2026'

AUTOR = ('Laís Abreu é arquiteta e urbanista, com pós-graduação lato sensu em Arquitetura Hospitalar pela '
         'Faculdade Israelita de Ciências da Saúde Albert Einstein (concluída em 2022), e atua no desenvolvimento de projetos arquitetônicos e documentação técnica para '
         'estabelecimentos de saúde.')

# Fontes oficiais efetivamente lidas (rótulo, URL)
F_MG = ('Governo de Minas Gerais: Solicitar avaliação de projeto arquitetônico', 'https://www.mg.gov.br/servico/solicitar-avaliacao-de-projeto-arquitetonico')
F_1002 = ('Anvisa: Perguntas & Respostas sobre a RDC 1002/2025 (2ª edição, 20/07/2026)', 'https://www.gov.br/anvisa/pt-br/assuntos/servicosdesaude/temas-em-destaque/PR__1002_2025_versao1_2026.pdf')
F_RDC1002 = ('RDC Anvisa 1.002, de 15/12/2025 (DOU 16/12/2025), texto na LegisWeb', 'https://www.legisweb.com.br/legislacao/?id=487860')
F_NT160 = ('Anvisa: Nota Técnica 160/2024 (cita a RDC 50/2002 e a RDC 51/2011 na avaliação de PBA)', 'https://www.gov.br/anvisa/pt-br/assuntos/servicosdesaude/novo-pac-saude/notas-tecnicas/nota-tecnica-160-2024')
F_CVS1 = ('Portaria CVS 1, de 9/1/2019 (Diário Oficial do Estado de SP, 31/01/2019)', 'https://ses.sp.bvs.br/wp-content/uploads/2021/09/E_PT-CVS-1_090119.pdf')
F_SP = ('Prefeitura de São Paulo: Laudo Técnico de Avaliação e DCFF', 'https://prefeitura.sp.gov.br/web/saude/w/vigilancia_em_saude/praca_de_atendimento/302055')
F_EST = ('Anvisa: Decisão nº 1, de 23/09/2026 (suspensão temporária da Nota Técnica 2/2024)', 'https://www.gov.br/anvisa/pt-br/assuntos/noticias-anvisa/2026/anvisa-suspende-temporariamente-nota-tecnica-sobre-servicos-de-estetica/sei_4496020_decisao.pdf/@@display-file/file')

def p(t): return f'<p>{t}</p>'
def ul(items): return '<ul>' + ''.join(f'<li>{i}</li>' for i in items) + '</ul>'
def table(head, rows): return '<div class="table-scroll"><table><thead><tr>' + ''.join(f'<th scope="col">{h}</th>' for h in head) + '</tr></thead><tbody>' + ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in rows) + '</tbody></table></div>'
def ol(items): return '<ol>' + ''.join(f'<li>{i}</li>' for i in items) + '</ol>'

ATUACAO = ul([
    'Diagnóstico do projeto, da atividade e do enquadramento, considerando CNAEs, imóvel e procedimentos realizados.',
    'Elaboração do Projeto Básico de Arquitetura (PBA) a partir do projeto que você já tem.',
    'Memorial Descritivo Sanitário e Memorial de Atividades, conforme a necessidade do processo.',
    'Emissão de RRT referente aos serviços técnicos efetivamente contratados.',
    'Preparação da documentação técnica.',
    'Protocolo junto à Vigilância Sanitária e acompanhamento até a primeira manifestação do órgão, incluídos no serviço. Quando o órgão exigir entrega presencial de documentos, o protocolo é feito por você, com a minha orientação.',
])
FORA = p('<strong>O que não faz parte do serviço:</strong> execução ou gerenciamento de obras, decoração de interiores sem relação com o projeto sanitário, pagamento ou emissão de taxas públicas em nome do cliente e a resposta às exigências da Vigilância Sanitária, que é um serviço à parte, com valor combinado em proposta. O Regulariza Saúde elabora o projeto e a documentação: a análise, a decisão e a licença são sempre da Vigilância Sanitária.')

PAGES = [
# ------------------------------------------------------------------ PBA
dict(
 id='pba', slug='projeto-basico-de-arquitetura-pba', track='click_cta_pba', crumb='Projeto Básico de Arquitetura (PBA)',
 title='Projeto Básico de Arquitetura (PBA) | Regulariza Saúde',
 desc='Elaboração de PBA, Memorial Descritivo Sanitário, RRT e documentação para Vigilância Sanitária de clínicas e consultórios. Solicite uma avaliação.',
 h1='Projeto Básico de Arquitetura (PBA) para Vigilância Sanitária',
 nugget='O Projeto Básico de Arquitetura (PBA) reúne os documentos técnicos de arquitetura (desenhos e memorial descritivo) que a Vigilância Sanitária pode pedir para avaliar a estrutura física, os ambientes e os fluxos de um estabelecimento de saúde. Se ele é exigido, e em que formato, varia conforme a atividade, o risco e o município ou estado.',
 cta1='Pedir diagnóstico pelo WhatsApp', cta_mid='Entenda o que seu estabelecimento precisa', cta_mid_btn='Pedir diagnóstico pelo WhatsApp', cta_end='Pedir diagnóstico pelo WhatsApp',
 msg='Olá! Gostaria de uma avaliação e orçamento para elaboração de Projeto Básico de Arquitetura (PBA) para Vigilância Sanitária.\n\nCidade/UF: ',
 service='Projeto Básico de Arquitetura (PBA) para Vigilância Sanitária',
 service_desc='Elaboração ou adequação do Projeto Básico de Arquitetura, memoriais descritivos e documentação técnica para avaliação pela Vigilância Sanitária.',
 sections=[
  ('O que é o Projeto Básico de Arquitetura (PBA)?',
   p('É a documentação de projeto de arquitetura usada na avaliação de estabelecimentos de saúde pelo Sistema Nacional de Vigilância Sanitária. Ela mostra, de forma técnica, como o espaço será organizado: ambientes, circulações, fluxos, acabamentos e a descrição das atividades.')
   + p('Na prática, o conjunto costuma incluir o projeto arquitetônico (plantas) e um relatório técnico ou memorial descritivo. O portal do Governo de Minas Gerais, por exemplo, lista entre os documentos do pedido de avaliação o memorial descritivo (com os objetivos e as atividades do estabelecimento e a especificação básica dos materiais de acabamento), o projeto arquitetônico básico segundo as normas da ABNT e a ART ou o RRT do autor do projeto.')
   + p('A Anvisa cita a RDC 50/2002 e a RDC 51/2011 entre as normas usadas na avaliação de PBA. A RDC 51/2011 trata dos requisitos mínimos para a análise, avaliação e aprovação de projetos físicos de estabelecimentos de saúde no Sistema Nacional de Vigilância Sanitária, e a análise segue a legislação sanitária local.')),
  ('Quais estabelecimentos podem precisar de um PBA?',
   p('Dependendo da atividade, do risco e das regras locais, o PBA pode ser pedido para:')
   + ul(['clínicas médicas e consultórios;', 'clínicas e consultórios odontológicos;', 'serviços de estética, conforme os procedimentos realizados;', 'clínicas de vacinação;', 'laboratórios;', 'serviços de cirurgia ambulatorial;', 'Instituições de Longa Permanência para Idosos;', 'outros estabelecimentos assistenciais de saúde.'])
   + p('<strong>Isso não significa que todos precisam.</strong> A exigência de projeto depende do enquadramento sanitário da atividade e do procedimento da Vigilância Sanitária local. A própria RDC 51/2011 permite que os órgãos locais simplifiquem a análise para atividades de baixa complexidade. Em Minas Gerais, por exemplo, a aprovação do projeto pelo Estado se aplica a atividades de alto risco (nível de risco III), com algumas atividades dispensadas; a Vigilância Sanitária do município informa quem aprova o projeto no seu caso.')),
  ('O que está incluído na elaboração do PBA?', p('O que será feito e o valor ficam combinados por escrito antes de começar. O serviço inclui:') + ATUACAO + FORA, 'cta'),
  ('Qual a diferença entre projeto de interiores e projeto para Vigilância Sanitária?',
   p('Um projeto de interiores define estética, mobiliário e ambientação. Um projeto para Vigilância Sanitária é um documento técnico: demonstra que a atividade pretendida cabe no imóvel, com ambientes, fluxos, acessibilidade, acabamentos e instalações compatíveis com os requisitos sanitários da atividade.')
   + p('As duas atividades são complementares e cada uma exige conhecimentos próprios. Por isso, o projeto sanitário pode ser feito em parceria com o profissional que assina os interiores. A área da saúde tem normas e rotinas específicas (controle de infecção, fluxo de pacientes e de materiais).')),
  ('Como funciona o atendimento remoto?',
   ol(['<strong>Primeiro contato.</strong> Você informa o tipo de estabelecimento, a cidade e a situação atual (vai abrir, já tem planta, recebeu exigência).',
       '<strong>Diagnóstico.</strong> Eu avalio o projeto, a atividade, os CNAEs, o imóvel e os procedimentos para indicar o que provavelmente será necessário.',
       '<strong>Proposta.</strong> Você recebe por escrito o que será feito, as condições comerciais e o prazo do meu trabalho.',
       '<strong>Documentos.</strong> Você envia planta ou levantamento do imóvel, fotos, medidas, o contrato ou a matrícula, quando houver, e o relatório de exigências, se existir.',
       '<strong>Projeto e documentação.</strong> Eu elaboro o PBA, os memoriais e o RRT, como combinado na proposta.',
       '<strong>Protocolo e acompanhamento.</strong> Incluídos no serviço: eu organizo o protocolo e acompanho até a primeira manifestação da Vigilância Sanitária. Responder a exigências é um serviço à parte.'])
   + p('<strong>Limitações do formato remoto:</strong> o trabalho depende de planta ou levantamento métrico confiável do imóvel e das diretrizes da Vigilância Sanitária local. Se os dados não estiverem confiáveis, eu indico o que precisa ser levantado antes de seguir.')),
 ],
 faq=[
  ('Toda clínica precisa de PBA?', 'Não necessariamente. A exigência depende do enquadramento da atividade (que considera o CNAE e os procedimentos realizados) e das regras da Vigilância Sanitária do município ou do estado. Por isso o primeiro passo é o diagnóstico do seu caso.'),
  ('Quem pode elaborar um PBA?', 'É um projeto de arquitetura e engenharia, que deve ser assinado por profissional habilitado, com a responsabilidade técnica registrada em RRT (arquitetos, no CAU) ou ART (engenheiros, no CREA). Os órgãos de Minas Gerais e de São Paulo (capital) pedem esse registro. Confirme sempre a exigência da Vigilância Sanitária local.'),
  ('Posso utilizar a planta arquitetônica existente?', 'Em muitos casos a planta existente é o ponto de partida, mas ela precisa representar o imóvel como ele é e permitir mostrar os ambientes, fluxos e acabamentos que a análise sanitária considera. No diagnóstico eu verifico se ela serve como base ou se será preciso levantar o imóvel novamente.'),
  ('Quanto custa um projeto para Vigilância Sanitária?', 'Não existe valor único. O custo depende da área, da atividade e dos procedimentos, do estado da documentação, de quais serviços serão contratados (diagnóstico, PBA, resposta a exigências) e do município ou estado. Você recebe uma proposta por escrito depois do diagnóstico do caso. Taxas públicas, quando existirem, são separadas e pagas pelo próprio cliente.'),
  ('Quanto tempo demora o processo de aprovação?', 'São dois prazos distintos. O prazo de elaboração do projeto é combinado na proposta. O prazo de análise e a decisão pertencem à Vigilância Sanitária e variam por órgão. Nenhum profissional pode garantir aprovação, prazo de análise ou licença.'),
 ],
 related=[('LTA e avaliação físico-funcional em São Paulo', '/laudo-tecnico-de-avaliacao-lta-sao-paulo/'), ('Projeto para Vigilância Sanitária em Minas Gerais', '/projeto-arquitetonico-vigilancia-sanitaria-mg/'), ('Consultórios e clínicas odontológicas', '/projeto-vigilancia-sanitaria-consultorio-odontologico/'), ('Clínicas de estética', '/projeto-vigilancia-sanitaria-clinica-estetica/')],
 sources=[F_MG, F_NT160, F_1002],
),
# ------------------------------------------------------------------ LTA SP
dict(
 id='lta-sp', slug='laudo-tecnico-de-avaliacao-lta-sao-paulo', track='click_cta_lta', crumb='LTA em São Paulo',
 title='LTA para Vigilância Sanitária em São Paulo | Regulariza Saúde',
 desc='Projeto, documentação técnica e protocolo para a avaliação físico-funcional (LTA/DCFF) de estabelecimentos de saúde em São Paulo. Atendimento remoto.',
 h1='Laudo Técnico de Avaliação (LTA) para Vigilância Sanitária em São Paulo',
 nugget='No Estado de São Paulo, o Laudo Técnico de Avaliação (LTA) é a decisão da Vigilância Sanitária sobre a avaliação físico-funcional do projeto de uma edificação que abriga atividade de interesse da saúde. O Regulariza Saúde elabora o projeto e a documentação técnica e faz o protocolo do pedido; a emissão do LTA é sempre do órgão sanitário.',
 cta1='Pedir diagnóstico pelo WhatsApp', cta_mid='Descubra quais documentos podem ser necessários', cta_mid_btn='Pedir diagnóstico pelo WhatsApp', cta_end='Pedir diagnóstico pelo WhatsApp',
 msg='Olá! Preciso de orientação e orçamento para projeto, documentação e protocolo de LTA ou DCFF de um estabelecimento de saúde. Gostaria de entender os documentos e as etapas necessários.\n\nCidade/UF: ',
 service='Projeto, documentação técnica e protocolo para avaliação físico-funcional (LTA/DCFF)',
 service_desc='Elaboração do projeto arquitetônico, dos memoriais e do RRT, organização da documentação e protocolo do pedido de avaliação físico-funcional (LTA) ou de DCFF na Vigilância Sanitária, com atendimento remoto.',
 sections=[
  ('O que é o LTA e quando ele é necessário?',
   p('A Portaria CVS 1/2019, do Centro de Vigilância Sanitária de São Paulo, define o LTA como o “documento que expressa decisão do órgão de vigilância sanitária competente sobre a avaliação física funcional do projeto de edificação, e seus complementos, que abriga atividade de interesse da saúde”.')
   + p('A mesma portaria estabelece que os estabelecimentos sujeitos à avaliação físico-funcional do projeto devem atender à Portaria CVS 10/2017. Quais atividades estão sujeitas a essa avaliação depende do enquadramento e das regras do órgão sanitário do município: a lista é definida pela norma e pela Vigilância Sanitária local, e não por este site.')
   + p('<strong>Na capital paulista o documento é outro:</strong> veja a seção sobre a DCFF. Em outros municípios paulistas, confirme com a Vigilância Sanitária local qual documento se aplica.')),
  ('Na capital paulista, o LTA foi substituído pela DCFF',
   p('Segundo a Prefeitura de São Paulo, desde a Portaria SMS/COVISA 404/2024 (publicada em junho de 2024) o LTA foi substituído pela Declaração de Conformidade Físico Funcional (DCFF). Ela acompanha os pedidos de licença de funcionamento sanitária inicial, de alteração de endereço e de ampliação de atividades que alterem a estrutura física.')
   + p('Para o pedido, a Prefeitura lista a DCFF, a ART ou o RRT do profissional de engenharia ou arquitetura responsável pelo projeto físico e o Memorial Descritivo de Atividades. O Regulariza Saúde elabora o projeto, o RRT e os memoriais, organiza a documentação e faz o protocolo do pedido. Quem assina cada documento e como o envio é feito são confirmados com a Vigilância Sanitária antes de começar.')),
  ('Qual a diferença entre LTA e PBA?',
   p('<strong>LTA e PBA são coisas diferentes.</strong> O LTA é uma decisão da Vigilância Sanitária. O Projeto Básico de Arquitetura (PBA) é um conjunto de documentos técnicos de projeto, elaborado por profissional habilitado. Em São Paulo, o projeto e os documentos técnicos são a base que o órgão sanitário avalia; o resultado dessa avaliação é o que o órgão formaliza.')
   + p('Cada órgão pode ter exigências próprias sobre a forma de apresentar o projeto. Por isso, a nomenclatura e os documentos pedidos devem ser confirmados no município do estabelecimento antes de começar.')),
  ('Quem emite o LTA e quem elabora o projeto e a documentação?',
   p('<strong>Quem emite o LTA</strong> é a Vigilância Sanitária competente. Nenhum arquiteto ou escritório emite o LTA nem pode antecipar o seu resultado.')
   + p('<strong>Quem elabora o projeto e a documentação técnica</strong> é um profissional habilitado, com responsabilidade técnica registrada em ART ou RRT. A Prefeitura de São Paulo, por exemplo, pede a ART ou o RRT do profissional de engenharia ou arquitetura responsável pelo projeto físico.')
   + p('O Regulariza Saúde atua nessa etapa: projeto arquitetônico, memoriais, RRT, organização da documentação e <strong>protocolo do pedido</strong> na Vigilância Sanitária.')),
  ('Atendimento remoto em todo o Brasil, com projetos em São Paulo',
   p('O atendimento é remoto e abrange o Brasil inteiro; esta página trata do Estado de São Paulo. Atendo estabelecimentos em municípios paulistas como São Paulo, Campinas, Guarulhos, Barueri, Osasco, Jundiaí, Ribeirão Preto, São José do Rio Preto, Santos, São Bernardo do Campo e Sorocaba, entre outros.')
   + p('<strong>Os municípios não seguem, necessariamente, o mesmo fluxo de protocolo ou os mesmos documentos.</strong> A capital, por exemplo, adota a DCFF. Antes de começar, eu levanto com a Vigilância Sanitária do seu município como o pedido deve ser feito.'), 'cta'),
  ('Quais documentos podem ser necessários?',
   p('Depende da atividade, do porte e do município. Na capital, os documentos da DCFF estão na seção acima. Nos demais municípios, eles seguem a portaria estadual e a orientação do órgão local.')
   + p('Além deles, normalmente preciso de planta ou levantamento do imóvel, fotos e a descrição das atividades e procedimentos.')),
  ('Como funciona o trabalho até a primeira manifestação da VISA?',
   ol(['Diagnóstico da atividade, do imóvel e do município.', 'Proposta por escrito, com o que será feito e as condições comerciais.', 'Elaboração do projeto, dos memoriais e do RRT, como combinado na proposta.', 'Organização da documentação e protocolo do pedido na Vigilância Sanitária.', 'Acompanhamento até a primeira manifestação do órgão sanitário, incluído no serviço.'])
   + p('A primeira manifestação, o prazo de análise e a decisão são da Vigilância Sanitária. O que acontece depois (novas rodadas de ajuste, por exemplo) é tratado conforme o que a proposta definir.') + FORA),
 ],
 faq=[
  ('Quem pode elaborar o LTA?', 'O LTA é emitido pela Vigilância Sanitária competente, e não elaborado por arquiteto ou engenheiro. O projeto e a documentação técnica que o órgão avalia são elaborados por profissional habilitado, com ART ou RRT.'),
  ('Quais documentos são necessários?', 'Depende da atividade e do município. Na capital, a Prefeitura de São Paulo lista a DCFF, a ART ou o RRT do responsável pelo projeto físico e o Memorial Descritivo de Atividades. Nos outros municípios, confirme com a Vigilância Sanitária local.'),
  ('Como solicitar a avaliação?', 'O pedido é feito junto à Vigilância Sanitária do município, pelo canal que ela definir. Eu preparo o projeto e a documentação e organizo o protocolo. Como o procedimento muda de município para município, levanto o caminho correto antes de começar.'),
  ('Qual o prazo de análise?', 'O prazo de análise é do órgão sanitário e varia. Por isso, não prometo prazos de aprovação. O prazo de elaboração do projeto é combinado na proposta.'),
  ('É necessário elaborar novo projeto para uma reforma?', 'Depende. Na capital paulista, a DCFF acompanha pedidos de ampliação de atividades que alterem a estrutura física do estabelecimento. Em outros municípios, a regra pode ser diferente. Em reformas, eu avalio o que muda no layout e nas atividades para indicar se é preciso apresentar projeto novo ou atualizado.'),
 ],
 related=[('Projeto Básico de Arquitetura (PBA)', '/projeto-basico-de-arquitetura-pba/'), ('Projeto para Vigilância Sanitária em Minas Gerais', '/projeto-arquitetonico-vigilancia-sanitaria-mg/')],
 sources=[F_CVS1, F_SP],
),
# ------------------------------------------------------------------ MG
dict(
 id='mg', slug='projeto-arquitetonico-vigilancia-sanitaria-mg', track='click_cta_mg', crumb='Vigilância Sanitária em Minas Gerais',
 title='Projeto para Vigilância Sanitária em MG | Regulariza Saúde',
 desc='Elaboração de projetos arquitetônicos e documentação para Vigilância Sanitária em Minas Gerais. Atendimento técnico para clínicas e consultórios.',
 h1='Projeto Arquitetônico para Vigilância Sanitária em Minas Gerais',
 nugget='Em Minas Gerais, a aprovação de projeto arquitetônico pela Vigilância Sanitária Estadual se aplica a estabelecimentos de alto risco (nível de risco III), com algumas atividades dispensadas. Quem aprova o projeto do seu estabelecimento é informado pela Vigilância Sanitária do município, e o pedido estadual é feito no sistema VISA Digital.',
 cta1='Pedir diagnóstico pelo WhatsApp', cta_mid='Solicite uma avaliação técnica', cta_end='Pedir diagnóstico pelo WhatsApp',
 msg='Olá! Tenho um estabelecimento de saúde em Minas Gerais e preciso de orientação sobre projeto arquitetônico e documentação para Vigilância Sanitária. Gostaria de avaliar meu caso.',
 service='Projeto arquitetônico e documentação para Vigilância Sanitária em Minas Gerais',
 service_desc='Elaboração de projeto arquitetônico, memoriais e documentação técnica para a Vigilância Sanitária em Minas Gerais.',
 sections=[
  ('Como funciona a análise de projetos pela Vigilância Sanitária em Minas Gerais?',
   p('Há três camadas de regras: as normas federais (como a RDC 50/2002 e a RDC 51/2011, da Anvisa), a legislação estadual e os procedimentos de cada Vigilância Sanitária municipal. O portal do Governo de Minas informa que a classificação de risco considera a atividade econômica (CNAE) e que, para atividades de nível de risco III em que a responsabilidade é do Estado, o projeto é aprovado pela Vigilância Sanitária Estadual.')
   + p('Algumas atividades são dispensadas dessa aprovação, conforme a Resolução SES/MG 10.601, de 21 de outubro de 2025. <strong>Para saber quem aprova o projeto do seu estabelecimento, a orientação oficial é procurar a Vigilância Sanitária do município.</strong>')),
  ('O que é o RAPA e quando ele é utilizado?',
   p('“RAPA” é o nome do módulo do sistema VISA Digital, da Secretaria de Estado de Saúde de Minas Gerais, usado para solicitar a avaliação de projeto arquitetônico (o manual oficial se chama “Manual VISA Digital Módulo RAPA”).')
   + p('Ele é usado quando a Vigilância Sanitária municipal orienta que o pedido de aprovação precisa ser feito junto à Vigilância Sanitária Estadual. O acesso exige conta no gov.br. <strong>Não é um procedimento obrigatório em todos os municípios nem para todos os estabelecimentos:</strong> depende do risco da atividade e do órgão responsável.')),
  ('Quais documentos podem ser necessários?',
   p('Segundo o portal do Governo de Minas, o pedido de avaliação de projeto arquitetônico pelo Estado reúne:')
   + ul(['relatório técnico ou memorial descritivo (objetivos e atividades, especificação básica dos acabamentos, descrição dos sistemas de ventilação mecânica e ar condicionado, quando previstos);', 'projeto arquitetônico básico de acordo com as normas da ABNT e com as leis e normas municipais, estaduais e federais;', 'memória de cálculo das áreas a adequar, reformar, construir ou ampliar, quando o estabelecimento não for isento da taxa de análise;', 'ART (CREA) ou RRT (CAU) de autoria do projeto, quitada;', 'Termo de Ciência do Proprietário e Termo de Responsabilidade Técnica, nos modelos da SES-MG.'])
   + p('A taxa de análise é gerada pelo próprio sistema e paga pelo requerente: ela não faz parte do serviço do Regulariza Saúde. Em processos municipais, a lista pode ser diferente.'), 'cta'),
  ('Atendimento em Belo Horizonte, Uberlândia e interior de Minas Gerais',
   p('O atendimento é remoto e cobre Belo Horizonte, Uberlândia e o interior de Minas Gerais. <strong>Os municípios não têm necessariamente procedimentos idênticos:</strong> alguns publicam formulários próprios e, em alguns casos, a análise é feita pelo órgão municipal. Antes de preparar a documentação, eu levanto como o seu município conduz o processo.')
   + ATUACAO),
  ('Como funciona o acompanhamento até a primeira manifestação da VISA?',
   ol(['Diagnóstico do estabelecimento, da atividade (CNAE) e do município.', 'Definição de quem aprova o projeto, com base na orientação da Vigilância Sanitária municipal.', 'Elaboração do projeto, dos memoriais e do RRT.', 'Preparação da documentação e protocolo, incluído no serviço.', 'Acompanhamento até a primeira manifestação do órgão sanitário, incluído no serviço.'])
   + p('O prazo de análise e a decisão são da Vigilância Sanitária. Novas rodadas de ajuste depois da primeira manifestação são tratadas conforme a proposta contratada.') + FORA),
 ],
 faq=[
  ('Como saber se minha clínica precisa apresentar projeto?', 'Pela classificação de risco da atividade (que considera o CNAE) e pela orientação da Vigilância Sanitária do seu município. A aprovação estadual de projeto se aplica a atividades de alto risco, com algumas dispensadas. Eu faço esse diagnóstico para o seu caso.'),
  ('O procedimento é municipal ou estadual?', 'Pode ser os dois. A Vigilância Sanitária municipal orienta se o pedido deve ir ao Estado; quando vai, é feito no VISA Digital. A inspeção e outras etapas do licenciamento podem permanecer com o município.'),
  ('O que é o RAPA?', 'É o módulo do sistema VISA Digital, da Secretaria de Estado de Saúde de Minas Gerais, para solicitar a avaliação de projeto arquitetônico. Não se aplica a todos os estabelecimentos nem a todos os municípios.'),
  ('Posso utilizar uma planta existente?', 'Em muitos casos ela é o ponto de partida, desde que represente o imóvel como ele é. O pedido exige projeto arquitetônico básico de acordo com as normas da ABNT e o memorial descritivo. Verificamos se a planta existente serve ou precisa ser refeita.'),
  ('O que acontece quando a Vigilância Sanitária solicita alterações?', 'O órgão pode pedir ajustes no projeto ou na documentação. O acompanhamento até a primeira manifestação está incluído no serviço. Responder às exigências é um serviço à parte, com valor combinado em proposta.'),
 ],
 related=[('Projeto Básico de Arquitetura (PBA)', '/projeto-basico-de-arquitetura-pba/'), ('Consultórios e clínicas odontológicas', '/projeto-vigilancia-sanitaria-consultorio-odontologico/'), ('Clínicas de estética', '/projeto-vigilancia-sanitaria-clinica-estetica/')],
 sources=[F_MG, F_NT160],
),
# ------------------------------------------------------------------ ODONTO
dict(
 id='odonto', slug='projeto-vigilancia-sanitaria-consultorio-odontologico', track='click_cta_odontologia', crumb='Consultórios odontológicos',
 title='Projeto para Vigilância Sanitária Odontológica | Regulariza Saúde',
 desc='Projeto arquitetônico e documentação para consultórios e clínicas odontológicas. Avaliação de processamento de materiais, fluxos e requisitos sanitários.',
 h1='Projeto Arquitetônico para Consultórios e Clínicas Odontológicas',
 nugget='Eu faço o projeto e a documentação do seu consultório conforme a RDC 1002/2025, da Anvisa, e as regras da Vigilância Sanitária local. Se o seu consultório precisa apresentar projeto depende do enquadramento, e o diagnóstico confirma isso.',
 cta1='Pedir diagnóstico pelo WhatsApp', cta_mid='Conte o seu caso e receba o orçamento por escrito', cta_mid_btn='Pedir diagnóstico pelo WhatsApp', cta_end='Pedir diagnóstico pelo WhatsApp',
 msg='Olá! Tenho um consultório/clínica odontológica e preciso de orientação sobre projeto arquitetônico e documentação para Vigilância Sanitária.',
 service='Projeto arquitetônico e documentação para consultórios e clínicas odontológicas',
 service_desc='Elaboração de projeto arquitetônico, memoriais e documentação técnica para consultórios e clínicas odontológicas, conforme a RDC 1002/2025 e as regras da Vigilância Sanitária local.',
 sections=[
  ('Quando um consultório odontológico precisa apresentar projeto à Vigilância Sanitária?',
   p('<strong>Não é uma regra única para todos os consultórios.</strong> A exigência varia conforme o enquadramento da atividade, os procedimentos realizados e as regras da Vigilância Sanitária do município ou do estado.')
   + p('A RDC 1002/2025, de 15 de dezembro de 2025, se aplica a todos os serviços que prestam assistência odontológica no país, públicos ou privados. Ela define classes de consultório (individual de classe I e de classe II, coletivo) e o centro cirúrgico odontológico, em função da estrutura física e dos equipamentos necessários à segurança do paciente. Em seu material de perguntas e respostas, a Anvisa lembra que a análise de projeto segue a legislação sanitária local (RDC 51/2011) e que o órgão local pode simplificar a avaliação para atividades de baixa complexidade.')),
  ('Como eu posso ajudar?', ATUACAO + FORA.replace('O Regulariza Saúde elabora', 'Eu elaboro')),
  ('Quais aspectos técnicos merecem atenção em uma clínica odontológica?',
   p('Cada consultório tem uma realidade própria. Em geral, o projeto deve considerar:')
   + ul(['<strong>Processamento de produtos para saúde:</strong> onde e como os instrumentais são limpos, desinfetados ou esterilizados, e o fluxo unidirecional entre área suja e área limpa;', '<strong>Fluxos</strong> de pacientes, profissionais, materiais e resíduos;', '<strong>Ambiente de assistência</strong> e equipamentos, conforme a classe do consultório;', '<strong>Radiologia</strong>, quando houver equipamento de raio-X, com requisitos próprios de proteção radiológica;', '<strong>Acessibilidade</strong> e sanitários;', '<strong>Instalações e acabamentos</strong> adequados à limpeza.'])
   + p('Os ambientes e a estrutura mudam conforme a classe do consultório e os procedimentos. <strong>Não há um conjunto de ambientes obrigatório igual para todos.</strong> As áreas mínimas que a RDC 1002/2025 fixa estão resumidas em <a href="/rdc-1002-2025-consultorio-odontologico/">RDC 1002/2025: o que muda na estrutura do consultório</a>. A Vigilância do seu município pode pedir mais.')),
  ('Processamento de materiais: a “CME odontológica”',
   p('Muitos profissionais chamam a área de limpeza e esterilização de “CME”. A Anvisa esclarece que a nomenclatura CME (Centro de Material e Esterilização) não se aplica à realidade ambulatorial dos serviços odontológicos: a RDC 1002/2025 fala em ambientes de processamento de produtos para saúde.')
   + p('A norma prevê três alternativas de estrutura: bancada setorizada exclusiva dentro da área de assistência, sala única e exclusiva para processamento, ou duas salas (suja e limpa). Consultórios coletivos e centros cirúrgicos odontológicos não podem usar a bancada setorizada. O serviço também pode terceirizar o processamento com empresa regularizada junto à autoridade sanitária, e nesse caso o protocolo precisa estar documentado.')
   + p('Na elaboração do projeto, eu verifico qual alternativa é viável no seu imóvel e como demonstrá-la nas plantas e no memorial.'), 'cta'),
  ('Quais documentos são necessários?',
   p('Varia conforme o órgão sanitário local. Em geral, o processo pode reunir o projeto arquitetônico, o memorial descritivo e de atividades, o RRT (registro de responsabilidade técnica no CAU) ou a ART (o equivalente no CREA) do autor do projeto e os formulários do município ou do estado. Para consultórios já licenciados, a Anvisa informa que os serviços devem se adequar à RDC 1002/2025 no prazo de 360 dias contado da publicação da norma, inclusive quanto à estrutura física, salvo impossibilidades técnicas analisadas caso a caso. Esse prazo terminou em dezembro de 2026 (art. 182).')),
 ],
 faq=[
  ('Consultório odontológico com uma cadeira precisa de projeto?', 'A resposta vem da Vigilância Sanitária local. A RDC 1002/2025 se aplica a todo serviço que presta assistência odontológica, mas a exigência de apresentar projeto e o seu formato dependem do enquadramento e do órgão responsável. O diagnóstico indica o que vale para o seu caso.'),
  ('Como organizar o processamento de instrumentais?', 'A norma prevê três alternativas de estrutura, descritas na seção sobre processamento de materiais. Eu verifico qual delas cabe no seu imóvel e como demonstrá-la nas plantas e no memorial.'),
  ('É necessário ter expurgo?', 'A RDC 1002/2025 não impõe um modelo único. O que a norma exige é um fluxo organizado entre área suja e área limpa, dentro de uma das alternativas de estrutura de processamento. A escolha é feita pelo serviço, conforme a necessidade do serviço e a viabilidade do imóvel.'),
  ('Quais cuidados devem ser observados na sala de raio-X?', 'Se houver equipamento de raio-X, existem requisitos específicos de proteção radiológica, que dependem do equipamento e das normas vigentes, e devem ser confirmados com um profissional da área e com a Vigilância Sanitária. No projeto, a sala é prevista como ambiente próprio com localização e fluxos compatíveis.'),
  ('Posso reformar meu consultório sem apresentar novo projeto?', 'Nem sempre é preciso um novo projeto. A Anvisa observa que a Vigilância Sanitária local pode dispensar a avaliação de um novo projeto, principalmente em adequações pequenas e de baixo risco sanitário, avaliadas caso a caso. Reformas que mudem fluxos, ambientes ou o tipo de atendimento costumam exigir avaliação.'),
 ],
 related=[('RDC 1002/2025: o que muda na estrutura do consultório', '/rdc-1002-2025-consultorio-odontologico/'), ('Projeto Básico de Arquitetura (PBA)', '/projeto-basico-de-arquitetura-pba/'), ('Clínicas de estética', '/projeto-vigilancia-sanitaria-clinica-estetica/')],
 sources=[F_RDC1002, F_1002, F_NT160],
),
# ------------------------------------------------------------------ RDC 1002/2025 (guia indexável). Artigos conferidos no texto da norma em 14/12/2026.
dict(
 id='rdc1002', slug='rdc-1002-2025-consultorio-odontologico', track='click_cta_rdc1002', crumb='RDC 1002/2025',
 title='RDC 1002/2025: estrutura do consultório odontológico | Regulariza Saúde',
 desc='Áreas mínimas, processamento de instrumentais, sanitários, raio-X e quando a RDC 1002/2025 da Anvisa exige projeto (PBA) do consultório odontológico. Artigo por artigo.',
 h1='RDC 1002/2025: o que muda na estrutura do consultório odontológico',
 nugget='A RDC 1002/2025, da Anvisa, foi publicada em 16/12/2025 e vale para todo serviço que presta assistência odontológica. Ela fixa medidas mínimas para a estrutura física e exige Projeto Básico de Arquitetura (PBA), o projeto que a Vigilância Sanitária analisa, aprovado para abrir, reformar, ampliar ou mudar de endereço. Abaixo, o que a norma diz sobre a estrutura, com o número de cada artigo.',
 cta1='Enviar a planta pelo WhatsApp', cta_short='Enviar planta', cta_mid='Mande a planta e a cidade, e eu explico como funciona a análise do seu consultório', cta_mid_btn='Enviar a planta pelo WhatsApp', cta_end='Enviar a planta pelo WhatsApp',
 msg='Olá! Vim pelo site do Regulariza Saúde, pela página da RDC 1002/2025. Tenho um consultório odontológico e quero enviar a planta.\n\nCidade/UF: ',
 service='Projeto do consultório odontológico conforme a RDC 1002/2025',
 service_desc='Análise da planta e elaboração do Projeto Básico de Arquitetura (PBA) de consultórios e clínicas odontológicas conforme a RDC 1002/2025 e as regras da Vigilância Sanitária local.',
 sections=[
  ('Quando a norma exige projeto (PBA)',
   p('O PBA aprovado é obrigatório para todo serviço odontológico, incluindo estabelecimento novo, ampliação, reforma e mudança de endereço ou de atividade licenciada. A análise segue a RDC 51/2011 (art. 13).')
   + p('O consultório que não estava regularizado na Vigilância quando a norma saiu é tratado como estabelecimento novo, não importa há quanto tempo funciona (art. 13, parágrafo único). O que a RDC 1002 não trata, como instalações e fluxos não previstos nela, segue a RDC 50/2002 (art. 23).')
   + p('Em adequações pequenas e de baixo risco, a Vigilância local pode dispensar a análise de um projeto novo, caso a caso (Perguntas & Respostas da Anvisa).')),
  ('Áreas mínimas dos ambientes de atendimento',
   table(['Ambiente', 'Área mínima', 'Dimensão mínima'], [
     ['Atendimento sem anestesia (art. 14, I)', '7,5 m²', 'não fixada'],
     ['Consultório individual classe I, com ou sem sedação inalatória (art. 14, II e III)', '9 m²', '2,20 m'],
     ['Consultório individual classe II, com sedação endovenosa (art. 14, IV)', '12 m²; a recuperação pode ser na própria cadeira (§4º)', '3,00 m'],
     ['Consultório coletivo, por equipo (art. 14, V)', '9,0 m² por box', '2,50 m'],
     ['Sala de cirurgia do centro cirúrgico odontológico (art. 24, III)', '20,0 m²', '3,45 m, com pé-direito útil de 2,7 m']])
   + p('Todos pedem lavatório só para as mãos, com torneira que não exige contato das mãos, e bancada de apoio. Os consultórios pedem também ar comprimido, água fria e compressor com filtro, instalado em local arejado. No coletivo, as cadeiras são separadas por divisórias de no mínimo 2,0 m de altura (art. 14).')),
  ('Processamento dos instrumentais',
   p('A limpeza e a esterilização podem ficar em uma de três estruturas (art. 25):')
   + table(['Estrutura', 'O que a norma pede'], [
     ['Bancada exclusiva, dentro do consultório', 'Área suja e área limpa separadas por barreira de no mínimo 50 cm de altura. Cuba com 30 cm livres em pelo menos um lado. Área limpa com bancada de pelo menos 1,00 m. Não vale para consultório coletivo nem centro cirúrgico (art. 26).'],
     ['Sala única e exclusiva', '0,50 m² por equipamento odontológico, com no mínimo 4,80 m², dimensão mínima de 1,30 m e climatização.'],
     ['Duas salas', 'Uma de recepção e limpeza e outra de preparo e esterilização, cada uma com no mínimo 4,80 m².']])
   + ul(['O lavatório de mãos não pode ser usado em nenhuma etapa do processamento (art. 25, §2º).',
         'O fluxo vai sempre da área suja para a limpa (art. 29, parágrafo único).',
         'Quem terceiriza a esterilização com serviço licenciado ainda precisa de bancada exclusiva para a limpeza prévia, com cuba e 30 cm livres em um lado (art. 32).',
         'Quem faz desinfecção química por imersão precisa de sala exclusiva para isso (art. 33).']), 'cta'),
  ('Recepção, sanitários e acabamentos',
   ul(['Recepção e espera, sanitário e depósito de material de limpeza (DML) em ambientes separados (art. 17).',
       'Consultório individual classe I que não funciona como clínica pode juntar sanitário e DML, com armário com chave para os produtos de limpeza e ponto de água baixo (art. 17, parágrafo único).',
       'Clínica com até 2 consultórios: um sanitário adaptado para pessoa com deficiência, conforme a NBR 9050, basta (art. 18). Com 3 ou mais: sanitários separados para pacientes e funcionários, com pelo menos um acessível (art. 19).',
       'Em prédio de vários andares, o sanitário acessível fica dentro da clínica ou no mesmo andar (art. 21).',
       'Piso, paredes, teto e bancadas das áreas de atendimento lisos, impermeáveis e laváveis. Instalações embutidas ou em canaletas (art. 22).'])),
  ('Raio-X no consultório',
   ul(['O raio-X intraoral fixo pode ficar no próprio consultório individual se quem opera puder ficar a pelo menos 2,0 m do cabeçote e do paciente. A distância é dispensada se o disparador ficar fora da sala ou se o levantamento radiométrico permitir (art. 15).',
       'Um equipamento fixo de raio-X por consultório individual, e nenhum em sala com mais de um equipo (art. 15, §4º e §5º).',
       'Quem tem só raio-X intraoral, em consultório individual ou centro cirúrgico odontológico, não precisa aprovar projeto de blindagem (art. 16).'])),
  ('Prazo de adequação',
   p('A norma deu 360 dias, contados da publicação em 16/12/2025, para as adequações (art. 182). Esse prazo terminou em dezembro de 2026. Estabelecimentos novos e os que vão reabrir precisam atender à norma por completo (art. 182, §1º).')
   + p('A Anvisa informa que os serviços já licenciados também devem se adequar, inclusive na estrutura física, e que impossibilidades técnicas são analisadas caso a caso pela Vigilância (Perguntas & Respostas, itens 3.2.1 e 3.3.13). Descumprir a norma é infração sanitária (art. 185).')),
 ],
 faq=[
  ('A RDC 1002/2025 substitui a RDC 50/2002 no consultório?', 'Não por completo. O que a RDC 1002 não trata segue a RDC 50/2002 (art. 23), e a análise do projeto segue a RDC 51/2011 (art. 13).'),
  ('Meu consultório tem menos de 9 m². Preciso mudar?', 'O consultório individual classe I precisa de pelo menos 9 m² e 2,20 m de dimensão mínima (art. 14). Se a mudança for inviável no imóvel, a Vigilância analisa o caso. O diagnóstico mostra o que dá para ajustar.'),
  ('Posso esterilizar dentro do consultório?', 'Pode, em bancada exclusiva com área suja e limpa separadas por barreira de 50 cm (art. 25, I). Consultório coletivo e centro cirúrgico odontológico não podem usar essa opção (art. 26).'),
  ('Terceirizo a esterilização. Ainda preciso de bancada?', 'Precisa de bancada exclusiva para a limpeza prévia, com cuba e 30 cm livres em pelo menos um lado (art. 32, parágrafo único).'),
  ('Funciono há anos sem licença. A norma vale para mim?', 'Vale. O consultório que não estava regularizado quando a norma saiu é tratado como estabelecimento novo (art. 13, parágrafo único) e precisa atender à norma por completo (art. 182, §1º).'),
 ],
 related=[('Projeto para consultórios odontológicos', '/projeto-vigilancia-sanitaria-consultorio-odontologico/'), ('Projeto Básico de Arquitetura (PBA)', '/projeto-basico-de-arquitetura-pba/')],
 sources=[F_RDC1002, F_1002],
),
# ------------------------------------------------------------------ ESTÉTICA
dict(
 id='estetica', slug='projeto-vigilancia-sanitaria-clinica-estetica', track='click_cta_estetica', crumb='Clínicas de estética',
 title='Projeto para Vigilância Sanitária de Clínicas de Estética',
 desc='Projetos arquitetônicos e documentação técnica para clínicas de estética. Avaliação conforme procedimentos realizados e exigências sanitárias.',
 h1='Projeto Arquitetônico para Clínicas de Estética e Procedimentos Estéticos',
 nugget='O enquadramento sanitário de uma clínica de estética depende dos procedimentos realizados, e o licenciamento e a inspeção são, em regra, das vigilâncias sanitárias estaduais, distrital e municipais. A Anvisa reavalia o tema desde setembro de 2026. Por isso, o primeiro passo é conferir os procedimentos e a posição do órgão local.',
 cta1='Pedir diagnóstico pelo WhatsApp', cta_mid='Solicite uma avaliação técnica', cta_end='Pedir diagnóstico pelo WhatsApp',
 msg='Olá! Tenho uma clínica de estética e gostaria de avaliar a necessidade de projeto arquitetônico e documentação para Vigilância Sanitária. Gostaria de informar os procedimentos realizados e receber orientação.',
 service='Projeto arquitetônico e documentação para clínicas de estética',
 service_desc='Elaboração de projeto arquitetônico, memoriais e documentação técnica para clínicas de estética, conforme os procedimentos realizados e as exigências da Vigilância Sanitária local.',
 sections=[
  ('Clínica de estética precisa de projeto para Vigilância Sanitária?',
   p('Depende dos procedimentos realizados e do entendimento da Vigilância Sanitária do seu município ou estado. <strong>Estabelecimentos de estética não têm, necessariamente, o mesmo enquadramento.</strong>')
   + p('A Nota Técnica 2/2024 da Anvisa distinguia serviços de saúde, que exigem execução ou supervisão por profissional de saúde habilitado, de serviços de interesse para a saúde, como estética e embelezamento, nos quais só poderiam ser usados produtos de aplicação externa regularizados. Em 23 de setembro de 2026, a Anvisa suspendeu temporariamente os efeitos dessa nota técnica, para reavaliar a matéria em grupo de trabalho. A decisão afirma que a suspensão não autoriza prática que a legislação veda e que as normas sanitárias vigentes continuam exigíveis.')
   + p('Na prática, procedimentos que envolvem produtos injetáveis, agulhas ou outros atos invasivos tendem a ser analisados com mais rigor pelas vigilâncias locais. Esse enquadramento é decidido caso a caso pelo órgão sanitário e deve ser conferido antes de investir em reforma ou projeto.')),
  ('Quais aspectos arquitetônicos devem ser avaliados?',
   p('Conforme a atividade, o projeto costuma tratar de:')
   + ul(['organização dos ambientes e separação de áreas;', 'lavatório para higienização das mãos;', 'fluxos de atendimento, de materiais e de resíduos;', 'limpeza e processamento de materiais, quando houver;', 'armazenamento de produtos e materiais;', 'descarte de resíduos e, quando houver, de perfurocortantes;', 'revestimentos e instalações compatíveis com a limpeza;', 'acessibilidade.'])
   + p('Quais desses itens são obrigatórios e como devem ser feitos depende do procedimento e do órgão local. Para serviços de saúde, a Anvisa cita, entre outras, a RDC 63/2011 (boas práticas de funcionamento) e a RDC 222/2018 (resíduos de serviços de saúde). Não generalizo exigências: eu avalio o seu caso.')),
  ('Já abriu sua clínica e recebeu uma exigência da Vigilância Sanitária?',
   p('É comum. O primeiro passo é ler o relatório com calma e separar o que é ajuste de projeto do que é rotina do serviço (documentos, treinamentos, protocolos). Na parte arquitetônica, eu avalio a planta existente, comparo com o que o órgão apontou e proponho as adequações necessárias, para que o projeto e a documentação respondam às exigências.')
   + p('A resposta, a análise e a decisão pertencem à Vigilância Sanitária, e não é possível garantir o resultado.'), 'cta'),
  ('Quais documentos podem ser necessários?',
   p('Dependem do enquadramento. Em geral, o processo pode reunir o projeto arquitetônico (quando exigido), o memorial descritivo e de atividades, o RRT do autor do projeto e os formulários do município ou do estado. Primeiro confirmamos com a Vigilância Sanitária local o que se aplica ao seu estabelecimento.')),
  ('Como funciona a contratação?',
   ol(['Você informa os procedimentos realizados, a cidade e a situação do imóvel.', 'Eu faço o diagnóstico do enquadramento e do espaço.', 'Você recebe por escrito o que será feito, as condições comerciais e o prazo do meu trabalho.', 'Eu elaboro o projeto e a documentação, como combinado na proposta.', 'Eu organizo o protocolo e o acompanhamento até a primeira manifestação do órgão, incluídos no serviço.']) + ATUACAO + FORA),
 ],
 faq=[
  ('Clínica de estética precisa de PBA?', 'Depende dos procedimentos e do órgão sanitário local. Não há uma resposta única para todas as clínicas de estética. O diagnóstico do seu caso indica se é preciso projeto e em que formato.'),
  ('Quais procedimentos alteram o enquadramento sanitário?', 'Quem decide é a Vigilância Sanitária do município ou do estado. Procedimentos com produtos injetáveis ou outros atos invasivos costumam ser tratados como atividade de saúde. A Anvisa reavalia o tema desde setembro de 2026, por isso confirme a posição do seu órgão local.'),
  ('Toda sala de procedimento precisa de pia?', 'Não existe resposta única. A necessidade e o tipo de lavatório dependem do procedimento e da exigência da Vigilância Sanitária. No projeto, eu avalio onde a higienização das mãos deve ficar, conforme os procedimentos informados.'),
  ('Coworking de estética precisa de projeto?', 'A Anvisa informa que o licenciamento sanitário é emitido para o serviço (a estrutura compartilhada) e não individualmente para cada profissional. A necessidade de projeto depende do enquadramento e do órgão local, e o projeto considera os ambientes e fluxos compartilhados.'),
  ('Como regularizar uma clínica que já está funcionando?', 'Começo pelo diagnóstico: quais procedimentos são realizados, qual a situação da licença e o que o imóvel permite. Depois proponho as adequações e preparo o projeto e a documentação exigidos pelo órgão local.'),
 ],
 related=[('Projeto Básico de Arquitetura (PBA)', '/projeto-basico-de-arquitetura-pba/'), ('Consultórios e clínicas odontológicas', '/projeto-vigilancia-sanitaria-consultorio-odontologico/')],
 sources=[F_EST, F_NT160, F_1002],
),
# ------------------------------------------------------------------ ARQUITETOS
dict(
 id='arquitetos', slug='parceria-tecnica-para-arquitetos', track='click_cta_arquitetos', crumb='Para arquitetos',
 title='Parceria técnica para arquitetos: PBA para Vigilância Sanitária',
 desc='Arquiteto ou designer com projeto de clínica ou consultório? Eu elaboro o PBA a partir do seu projeto, com memorial, RRT, protocolo e acompanhamento até a primeira manifestação.',
 h1='Parceria técnica para arquitetos e designers de interiores',
 nugget='Recebeu o projeto de uma clínica ou consultório e precisa levá-lo à Vigilância Sanitária? Eu elaboro o PBA a partir do seu projeto e aponto o que precisa mudar, para você não perder o cliente nem refazer obra.',
 cta1='Pedir diagnóstico pelo WhatsApp', cta_mid='Tem um projeto de saúde em mãos', cta_mid_btn='Pedir diagnóstico pelo WhatsApp', cta_end='Pedir diagnóstico pelo WhatsApp',
 msg='Olá! Vim pelo site do Regulariza Saúde. Sou arquiteto(a) ou designer e gostaria de conversar sobre parceria técnica em um projeto de saúde.\n\nCidade/UF: ',
 service='Parceria técnica para arquitetos: PBA a partir do projeto existente',
 service_desc='Elaboração do Projeto Básico de Arquitetura (PBA) a partir do projeto do arquiteto ou designer, com memorial descritivo, RRT, protocolo e acompanhamento até a primeira manifestação da Vigilância Sanitária, com atendimento remoto.',
 sections=[
  ('Por que projeto de saúde pede um olhar à parte',
   p('Projeto de clínica ou consultório precisa responder às normas sanitárias, como a RDC 50 da Anvisa, e às regras do órgão local: fluxos limpos e sujos, barreiras físicas, pontos de água, ventilação, revestimentos laváveis e memorial descritivo próprio.')
   + p('Se você recebeu um pedido assim, não precisa recusar o cliente nem arriscar retrabalho na obra. Eu cuido da parte sanitária, e o seu projeto e a sua identidade continuam sendo o ponto de partida.')),
  ('O que eu faço a partir do seu projeto',
   ul(['Diagnóstico do projeto, da atividade e do município, para apontar o que precisa mudar.',
       'Elaboração do Projeto Básico de Arquitetura (PBA) a partir do seu projeto.',
       'Memorial Descritivo Sanitário e Memorial de Atividades, conforme o processo.',
       'Registro do RRT no CAU em meu nome, porque assumo a responsabilidade técnica pelo PBA.',
       'Protocolo na Vigilância Sanitária e acompanhamento até a primeira manifestação do órgão, incluídos no serviço.'])
   + FORA, 'cta'),
  ('Como funciona',
   ol(['Você me conta o tipo de estabelecimento, a cidade e envia o projeto que já tem.',
       'Eu faço o diagnóstico e aponto o que precisa mudar.',
       'Você recebe por escrito o que será feito, o prazo do meu trabalho e o valor.',
       'Eu elaboro o PBA e a documentação, como combinado na proposta.',
       'Eu organizo o protocolo e acompanho até a primeira manifestação da Vigilância Sanitária.'])
   + p('Se a Vigilância apontar exigências, respondo a cada uma e ajusto o projeto e a documentação. Esse serviço é à parte, com valor combinado em proposta. Não há garantia de aprovação nem de prazo, porque a análise e a decisão são do órgão.')),
 ],
 faq=[
  ('Preciso refazer o meu projeto?', 'Não necessariamente. Eu parto do projeto que você já tem e aponto o que precisa mudar para atender às normas sanitárias. O que mudar, e como, fica combinado com você.'),
  ('Quem assume a responsabilidade técnica do PBA?', 'Eu. Registro o RRT no CAU em meu nome, porque assumo a responsabilidade técnica pelo PBA.'),
  ('Posso contratar só o diagnóstico?', 'Sim. O diagnóstico aponta o que precisa mudar antes de elaborar o PBA.'),
  ('Quanto custa?', 'O valor é definido por orçamento, depois que eu conheço o projeto, a atividade e o município. Você recebe por escrito, antes de começar.'),
  ('A Vigilância Sanitária pediu exigências. Quem responde?', 'Eu respondo às exigências e ajusto o projeto e a documentação. É um serviço à parte, com valor combinado em proposta, e não é possível garantir a aprovação.'),
  ('Você atende fora da minha cidade?', 'Sim. O atendimento é remoto, em todo o Brasil. O que muda de um município para outro são as exigências do órgão sanitário local, que eu confiro no diagnóstico.'),
 ],
 related=[('Projeto Básico de Arquitetura (PBA)', '/projeto-basico-de-arquitetura-pba/'), ('Vigilância Sanitária em Minas Gerais', '/projeto-arquitetonico-vigilancia-sanitaria-mg/')],
 sources=[F_NT160, F_1002],
),
# ------------------------------------------------------------------ PBA ODONTOLOGIA (página de anúncio)
# Pendências da Laís (ficam fora do texto publicado até ela confirmar). `python3 tools/checar.py` lista todas.
# CONFIRMAR: nome exato do curso no certificado (hoje: Pós-graduação em Arquitetura Hospitalar, Faculdade Israelita de Ciências da Saúde Albert Einstein, 2022).
# CONFIRMAR: primeira conversa é sem custo? Hoje a página diz só "sem compromisso".
# CONFIRMAR: diagnóstico é descontado do PBA? Em que condição? Se sim, dizer no bloco "O que está incluído" e no FAQ "Quanto custa" e voltar a pergunta do desconto ao FAQ da home (index.html).
# CONFIRMAR: publicar valor do diagnóstico (fixo ou "a partir de")?
# CONFIRMAR: tempo de resposta no WhatsApp e quem responde (passo 1 de "Como funciona").
# CONFIRMAR: prazo típico do PBA, forma de pagamento e contrato (FAQ "Quanto custa").
# CONFIRMAR: resposta do FAQ "Vou precisar fechar o consultório?".
# CONFIRMAR: planta anonimizada e autorização. Só então criar o bloco "Como é um PBA que eu entrego" e a imagem do hero. Nunca usar planta fictícia.
# CONFIRMAR: CTA final mais forte ("digo se o seu caso precisa de projeto novo, de ajustes ou só de documentação, e quanto custa o próximo passo"), se for assim no atendimento.
dict(
 id='pba-odonto', slug='pba/odontologia', track='click_cta_pba_odonto', crumb='PBA para odontologia', robots='noindex,follow',
 form=True, form_abre='Olá! Quero enviar a planta do meu consultório odontológico.', form_ref='ODONTO-RDC1002',
 form_h2='Enviar a planta', form_btn='Enviar a planta pelo WhatsApp', cta_short='Enviar planta',
 form_selects=[('situacao', 'Situação', ['Vou abrir o consultório', 'Vou reformar, ampliar ou mudar de endereço', 'Já tenho licença, de antes da RDC 1002', 'Nunca regularizei', 'Recebi exigência da Vigilância Sanitária']),
               ('planta', 'Tem a planta?', ['Sim', 'Não'])],
 form_hint='A primeira conversa é sem compromisso. O WhatsApp abre com a mensagem pronta: você confere e toca em Enviar.',
 hero_micro='A primeira conversa é sem compromisso. O valor vem por escrito, antes de começar.',
 # Título e subtítulo por grupo de anúncio (utm_content na URL final do Google Ads). Sem o parâmetro, vale o h1/nugget padrão.
 hero_var={
  'rdc1002': ('Seu consultório já está adequado à RDC 1002/2025?',
              'A RDC 1002/2025, da Anvisa, mudou o que a Vigilância Sanitária confere na estrutura do consultório, como a barreira de 50 cm entre área suja e limpa e as áreas mínimas. Eu analiso a sua planta, aponto o que precisa mudar e elaboro o Projeto Básico de Arquitetura (PBA) para a Vigilância.'),
  'abrir': ('Vai abrir, reformar ou mudar o consultório de endereço? A RDC 1002/2025 exige projeto (PBA).',
            'O Projeto Básico de Arquitetura (PBA) é o projeto que a Vigilância Sanitária analisa. Vale revisar a planta antes de assinar o aluguel ou começar a obra. Eu analiso a planta, aponto o que precisa mudar, elaboro o projeto, o memorial e o RRT, e organizo o protocolo.'),
 },
 steps=['Você envia a planta que já tem.', 'Eu aponto o que mudar e envio a proposta por escrito.', 'Eu elaboro o PBA e organizo o protocolo.'],
 final_h2='Mande a planta e saiba o que muda no seu consultório.',
 final_p='Diga a cidade e a situação. Na primeira conversa eu entendo o seu caso e digo por onde começar.',
 title='Projeto do consultório odontológico para a Vigilância Sanitária, RDC 1002/2025 | Regulariza Saúde',
 desc='Para abrir, reformar, ampliar ou mudar o consultório de endereço, a RDC 1002/2025 exige PBA aprovado. Eu analiso a planta, elaboro o projeto, o memorial e o RRT e organizo o protocolo.',
 h1='Projeto do consultório odontológico para a Vigilância Sanitária, já pela RDC 1002/2025',
 nugget='Para abrir, reformar, ampliar ou mudar o consultório de endereço, a RDC 1002/2025 da Anvisa exige Projeto Básico de Arquitetura (PBA) aprovado pela Vigilância Sanitária. Eu analiso a planta, aponto o que precisa mudar, elaboro o projeto, o memorial e o RRT, e organizo o protocolo.',
 cta1='Enviar a planta pelo WhatsApp', cta_mid='Mande a planta para conferir esses pontos', cta_mid_btn='Enviar a planta pelo WhatsApp', cta_end='Enviar a planta pelo WhatsApp',
 msg='Olá! Vim pelo site do Regulariza Saúde. Tenho um consultório odontológico e quero enviar a planta.\nRef: ODONTO-RDC1002\n\nCidade/UF: ',
 service='Projeto Básico de Arquitetura (PBA) para consultórios e clínicas odontológicas',
 service_desc='Elaboração do Projeto Básico de Arquitetura (PBA) de consultórios e clínicas odontológicas conforme a RDC 1002/2025, com memorial descritivo, RRT, protocolo e acompanhamento até a primeira manifestação da Vigilância Sanitária, com atendimento em todo o Brasil.',
 cards=('A RDC 1002/2025 vale para o seu consultório?', [
   ('Vai abrir o consultório', 'O PBA aprovado pela Vigilância é exigido antes de começar a atender (art. 13). Vale revisar a planta antes de assinar o aluguel ou começar a obra.', 'Vou abrir um consultório odontológico.'),
   ('Vai reformar, ampliar ou mudar de endereço', 'A norma também exige PBA nesses casos (art. 13). Vale conferir o projeto antes da obra.', 'Vou reformar, ampliar ou mudar o consultório de endereço.'),
   ('Já é licenciado, de antes da norma', 'A Anvisa informa que os serviços já licenciados devem se adequar, inclusive na estrutura física, no prazo de 360 dias contados da publicação da norma, em 16/12/2025 (Perguntas & Respostas, itens 3.2.1 e 3.3.13). Esse prazo terminou em dezembro de 2026 (art. 182). Para ajustes pequenos e de baixo risco, a Vigilância local pode dispensar um PBA novo, caso a caso.', 'Meu consultório já tem licença, de antes da RDC 1002.'),
   ('Nunca regularizou', 'Pela norma, o serviço não regularizado é tratado como estabelecimento novo, independentemente de há quanto tempo funciona (art. 13, parágrafo único).', 'Meu consultório nunca foi regularizado.'),
  ], 'Cada Vigilância municipal ou estadual aplica a norma com regras próprias. Eu confiro a da sua cidade.'),
 sections=[
  ('O que a RDC 1002/2025 pede na estrutura do consultório',
   ul(['<strong>Processamento dos instrumentais:</strong> bancada exclusiva com área suja e área limpa separadas por barreira de no mínimo 50 cm de altura; ou sala exclusiva com no mínimo 4,80 m²; ou duas salas (art. 25). A cuba precisa de 30 cm livres em pelo menos um lado, e a área limpa, de bancada com pelo menos 1 m.',
       '<strong>Lavatório de mãos:</strong> não pode ser usado em nenhuma etapa do processamento (art. 25, §2º).',
       '<strong>Fluxo:</strong> sempre da área suja para a limpa (art. 29).',
       '<strong>Consultório classe I:</strong> pelo menos 9 m² e 2,20 m de dimensão mínima (art. 14).',
       '<strong>Acessibilidade e sanitário:</strong> já eram obrigatórios; a norma definiu o número de sanitários conforme a classificação do serviço (Perguntas & Respostas, item 3.2.7).'])
   + p('Essa é uma parte da norma. O diagnóstico confere a sua planta contra ela e contra a regra da Vigilância da sua cidade.'), 'cta'),
  ('O que está incluído',
   ul(['<strong>Diagnóstico técnico</strong>, contratado à parte, com valor combinado por escrito: leio a planta, a atividade e as regras da Vigilância da sua cidade, e digo o que precisa mudar e em que ordem.',
       '<strong>Projeto Básico de Arquitetura (PBA):</strong> plantas com layout, fluxos, dimensões e acabamentos.',
       '<strong>Memorial descritivo e memorial de atividades</strong>, conforme o processo.',
       '<strong>RRT no CAU</strong> em meu nome, porque assumo a responsabilidade técnica pelo PBA.',
       '<strong>Protocolo e acompanhamento</strong> até a primeira resposta da Vigilância. Quando o órgão exige entrega presencial, o protocolo é feito por você, com a minha orientação.'])
   + p('<strong>Não incluído:</strong> obra, decoração, taxas públicas e a resposta às exigências da Vigilância, que é um serviço à parte, com valor combinado em proposta.')
   + p('Eu faço o projeto e a documentação. A análise e a licença são da Vigilância Sanitária, e ninguém pode garantir aprovação.')),
  ('Do envio da planta ao protocolo',
   ol(['Você manda a planta e conta a cidade e a situação do consultório.', 'Diagnóstico: eu aponto o que precisa mudar.', 'Proposta por escrito, com o prazo do meu trabalho e o valor.', 'Eu elaboro o PBA, o memorial e o RRT.', 'Protocolo e acompanhamento até a primeira resposta da Vigilância.'])
   + p('São dois prazos diferentes: o meu, que fica na proposta, e o da Vigilância, que é do órgão e varia por cidade.')
   + p('Se a Vigilância apontar exigências, respondo a cada uma e ajusto o projeto e a documentação. Esse serviço é à parte, com valor combinado em proposta.')),
 ],
 faq=[
  ('Já tenho licença sanitária. Preciso fazer alguma coisa?', 'Precisa conferir. A Anvisa informa que os serviços já licenciados devem se adequar à RDC 1002/2025, inclusive na estrutura física, no prazo de 360 dias contados da publicação da norma, em 16/12/2025, que terminou em dezembro de 2026. O diagnóstico compara o seu consultório com a norma e com a regra da Vigilância da sua cidade.'),
  ('Funciono há anos. Preciso de projeto novo?', 'Depende de o consultório estar regularizado. Pela RDC 1002/2025, o serviço que não está regularizado na Vigilância é tratado como estabelecimento novo, independentemente do tempo de funcionamento (art. 13, parágrafo único). Se ele já é licenciado, vale a resposta anterior.'),
  ('Não fiz reforma. Mesmo assim preciso me adequar?', 'Sim, na estrutura física, segundo o documento de perguntas e respostas da Anvisa (itens 3.2.1 e 3.3.13). Acessibilidade e sanitário já eram obrigatórios antes, pelo Decreto 5.296/2004 (item 3.2.7).'),
  ('Já tenho um PBA aprovado. Preciso de outro?', 'Talvez não. A estrutura precisa estar adequada, mas a Vigilância local pode dispensar um PBA novo, principalmente para ajustes pequenos e de baixo risco sanitário, caso a caso (Perguntas & Respostas, item 3.2.1). O diagnóstico mostra qual é o seu caso.'),
  ('Posso protocolar o projeto eu mesmo?', 'O PBA precisa de responsável técnico habilitado, com RRT ou ART. Quando a Vigilância da sua cidade pede entrega presencial, o protocolo é feito por você, com a minha orientação. Quem pode protocolar varia por local.'),
  ('E se a Vigilância pedir alterações?', 'Eu respondo às exigências e ajusto o projeto e a documentação. É um serviço à parte, com valor combinado em proposta, e não é possível garantir a aprovação.'),
  ('Vou precisar fechar o consultório?', 'Fazer o projeto não exige fechar. Se a adequação pedir obra, o tempo parado depende do que precisa mudar. O diagnóstico mostra o que muda e em que ordem.'),
  ('Quanto custa?', 'O diagnóstico é contratado à parte, com valor combinado por escrito. O valor do PBA depende da área, da atividade, do estado da documentação e do município, e é definido por orçamento depois que eu conheço o seu projeto. Você recebe por escrito, antes de começar.'),
  ('Não tenho a planta. E agora?', 'Nesse caso o levantamento de medidas é feito no local, por mim ou por um arquiteto parceiro. Como isso muda o orçamento, conte o seu caso no WhatsApp e eu explico como fica na sua cidade.'),
  ('Você atende a minha cidade?', 'Sim. O atendimento é remoto, em todo o Brasil. O que muda de um município para outro são as regras da Vigilância local, que eu confiro no diagnóstico.'),
 ],
 autor='Sou a Laís Abreu, arquiteta e urbanista (CAU A263615-8), com pós-graduação em Arquitetura Hospitalar pela Faculdade Israelita de Ciências da Saúde Albert Einstein (2022). Por isso leio a norma pelo fluxo dos instrumentais, pelo controle de infecção e pela rotina do consultório, não só pela metragem.',
 related=[('Guia para consultórios odontológicos', '/projeto-vigilancia-sanitaria-consultorio-odontologico/'), ('Projeto Básico de Arquitetura (PBA)', '/projeto-basico-de-arquitetura-pba/')],
 sources=[F_RDC1002, F_1002, F_NT160],
),
dict(
 id='lp-exigencia', slug='exigencia-vigilancia-sanitaria', track='click_cta_exigencia', crumb='Exigência da Vigilância Sanitária', robots='noindex,follow',
 form=True, form_abre='Olá! Recebi exigência da Vigilância Sanitária e quero ajuda para responder.', form_ref='EXIGENCIA',
 form_h2='Enviar minha exigência', form_btn='Enviar minha exigência no WhatsApp', cta_short='Enviar exigência',
 form_intro='Eu abro o WhatsApp com a mensagem pronta. Você envia a exigência, a planta e as fotos na conversa.',
 form_selects=[('tipo', 'Estabelecimento', ['Consultório ou clínica odontológica', 'Consultório ou clínica médica', 'Clínica de estética', 'Outro serviço de saúde']),
               ('prazo', 'Prazo para responder', ['Menos de 15 dias', 'De 15 a 30 dias', 'Mais de 30 dias', 'Não sei ou já venceu'])],
 form_hint='A primeira conversa é sem compromisso. A resposta às exigências é um serviço à parte, com valor combinado em proposta. A decisão é sempre da Vigilância Sanitária: não há garantia de aprovação nem de prazo.',
 steps=['Você envia a exigência recebida e a planta.', 'Eu analiso cada ponto e envio a proposta por escrito.', 'Eu ajusto o projeto, a documentação e protocolo a resposta.'],
 final_h2='Envie a exigência e saiba o que ela pede da sua clínica.',
 final_p='Envie a exigência e informe a cidade e o prazo do órgão. Na primeira conversa eu entendo o seu caso e digo por onde começar.',
 title='Exigência da Vigilância Sanitária em clínica: resposta técnica | Regulariza Saúde',
 desc='Recebeu exigência da Vigilância Sanitária? Eu analiso cada ponto, ajusto o projeto e a documentação da sua clínica e envio a proposta por escrito.',
 h1='Recebeu exigência da Vigilância Sanitária? Entenda o que mudar e em que ordem.',
 nugget='Envie a exigência e a planta pelo WhatsApp. Eu analiso cada ponto, separo o que é de projeto e o que é de documentação, e envio a proposta por escrito.',
 cta1='Enviar minha exigência no WhatsApp', cta_mid='Envie a exigência que você recebeu', cta_mid_btn='Enviar minha exigência no WhatsApp', cta_end='Enviar minha exigência no WhatsApp',
 msg='Olá! Vim pelo site do Regulariza Saúde. Recebi exigência da Vigilância Sanitária e quero ajuda para responder.\nRef: EXIGENCIA\n\nCidade/UF: ',
 service='Resposta técnica às exigências da Vigilância Sanitária',
 service_desc='Análise das exigências da Vigilância Sanitária e ajuste do projeto arquitetônico e da documentação técnica de clínicas e consultórios para a resposta ao órgão, com atendimento em todo o Brasil.',
 sections=[
  ('O que eu faço com a sua exigência', ul([
     'Leio cada item da exigência junto com a planta e separo o que é de projeto, o que é de documentação e o que depende da obra ou da rotina da clínica.',
     'Indico o que mudar e em que ordem.',
     'Ajusto o projeto (PBA) e os memoriais quando a exigência pede.',
     'Preparo a documentação técnica para a resposta.',
     'Registro no CAU o RRT dos serviços que você contratar.'])
   + p('<strong>O que não faz parte do serviço:</strong> execução ou gerenciamento de obras, pagamento ou emissão de taxas públicas em nome do cliente e documentos que não são de arquitetura, como os de rotina e operação da clínica. O Regulariza Saúde elabora o projeto e a documentação: a análise, a decisão e a licença são sempre da Vigilância Sanitária.')),
  ('Por que olhar a exigência inteira antes de responder',
   p('Responder item por item, sem olhar o conjunto, pode gerar uma nova exigência: uma mudança de layout para atender um ponto às vezes afeta outro fluxo. Por isso eu leio a exigência inteira, com a planta, antes de propor o que mudar.'), 'cta'),
  ('Como funciona',
   ol(['Você me envia a exigência, a planta e fotos do espaço, e informa o prazo do órgão.', 'Você recebe por escrito a análise de cada ponto (o que é de projeto, o que é de documentação e o que depende da obra ou da rotina da clínica), o prazo do meu trabalho e o valor.', 'Eu ajusto o projeto e a documentação, como combinado na proposta.', 'Eu protocolo a resposta no órgão, no formato que ele pede. Quando o órgão exigir entrega presencial de documentos, o protocolo é feito por você, com a minha orientação.'])
   + p('Se o prazo estiver curto, diga isso logo na primeira mensagem. Em alguns casos o órgão aceita pedido de prorrogação: confira no próprio documento ou com a Vigilância Sanitária.')),
 ],
 faq=[
  ('Quanto custa responder às exigências?', 'Depende da quantidade e do tipo de exigência, da área e do município. O valor é definido por orçamento depois que eu vejo a exigência e a planta, e você recebe por escrito antes de começar.'),
  ('O prazo para responder está curto. E agora?', 'Informe o prazo na primeira mensagem. Antes de fechar, eu digo por escrito o prazo do meu trabalho, para você ver se dá tempo antes de decidir.'),
  ('Você garante que a Vigilância vai aceitar a resposta?', 'Não. A análise e a decisão são sempre da Vigilância Sanitária. O que eu entrego é o projeto e a documentação ajustados a cada ponto da exigência.'),
  ('Não tenho a planta da clínica. E agora?', 'Nesse caso o levantamento de medidas é feito no local, por mim ou por um arquiteto parceiro. Como isso muda o orçamento, conte o seu caso no WhatsApp e eu explico como fica na sua cidade.'),
  ('O projeto foi feito por outro arquiteto. Você responde mesmo assim?', 'Sim. Eu analiso o projeto existente junto com a exigência. Quando for preciso alterá-lo, explico na proposta como ficam a autoria e a responsabilidade técnica, e registro o RRT no CAU dos serviços que eu executar.'),
  ('Vou precisar fazer um PBA novo?', 'Depende da exigência. Às vezes basta ajustar o projeto e a documentação; em outros casos o órgão pede o PBA. A análise da exigência mostra qual é o caso.'),
 ],
 related=[('Projeto Básico de Arquitetura (PBA)', '/projeto-basico-de-arquitetura-pba/')],
 sources=[F_NT160],
),
]

# ---------------------------------------------------------------------------------------------
def slug(t):
    t = unicodedata.normalize('NFD', re.sub('<[^>]+>', '', t)).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-z0-9]+', '-', t.lower()).strip('-')[:48]

def wa_url(msg): return f'https://wa.me/{WA}?text=' + quote(msg, safe='')

def wa_link(cls, label, pg, loc, msg=None):
    msg = msg or pg["msg"]
    return (f'<a class="{cls} whatsapp-link" href="{wa_url(msg)}" data-message="{escape(msg)}" '
            f'data-track="{pg["track"]}" data-cta-location="{loc}" target="_blank" rel="noopener noreferrer">{label}</a>')

HEADER = '''<header class="topbar"><div class="wrap nav"><a class="brand" href="/" aria-label="Regulariza Saúde — um serviço de Laís Abreu Arquitetura, início"><img class="brand-logo" src="/assets/logo/regulariza-saude-verde.svg" alt="" width="164" height="44"><span class="brand-by">Um serviço de<br>Laís Abreu Arquitetura</span></a><button class="menu-toggle" id="menuToggle" aria-expanded="false" aria-controls="navlinks" aria-label="Abrir menu">☰ Menu</button><nav class="navlinks" id="navlinks" aria-label="Navegação principal"><a href="/#servicos">Serviços</a><a href="/parceria-tecnica-para-arquitetos/">Para Arquitetos</a><a href="/#processo">Como funciona</a><a href="/#sobre">Sobre</a><a href="/#faq">Dúvidas frequentes</a><a class="btn btn-primary mobile-cta" href="#contato">{short}</a></nav>{cta}</div></header>'''

HEADER_LP = '''<header class="topbar"><div class="wrap nav nav-lp"><a class="brand" href="/" aria-label="Regulariza Saúde — um serviço de Laís Abreu Arquitetura, início"><img class="brand-logo" src="/assets/logo/regulariza-saude-verde.svg" alt="" width="164" height="44"><span class="brand-by">Um serviço de<br>Laís Abreu Arquitetura</span></a>{cta}</div></header>'''

FOOTER = '''<footer class="footer"><div class="wrap"><div class="footer-top"><div><a class="brand" href="/" aria-label="Regulariza Saúde — um serviço de Laís Abreu Arquitetura, início"><img class="brand-logo" src="/assets/logo/regulariza-saude-claro.svg" alt="" width="164" height="44" loading="lazy"><span class="brand-by">Um serviço de<br>Laís Abreu Arquitetura</span></a><p>Projetos arquitetônicos para regularização sanitária de estabelecimentos de saúde. Atendimento em todo o Brasil.</p></div><nav class="footer-links" aria-label="Links do rodapé"><a href="/#servicos">Serviços</a><a href="/parceria-tecnica-para-arquitetos/">Para Arquitetos</a><a href="/#processo">Como funciona</a><a href="/#sobre">Sobre</a><a href="/#faq">Dúvidas frequentes</a></nav></div><nav class="footer-links footer-guides" aria-label="Guias"><a href="/parceria-tecnica-para-arquitetos/">Arquitetos</a><a href="/projeto-basico-de-arquitetura-pba/">Projeto Básico (PBA)</a><a href="/laudo-tecnico-de-avaliacao-lta-sao-paulo/">Laudo técnico (LTA) em São Paulo</a><a href="/projeto-arquitetonico-vigilancia-sanitaria-mg/">Minas Gerais</a><a href="/projeto-vigilancia-sanitaria-consultorio-odontologico/">Odontologia</a><a href="/rdc-1002-2025-consultorio-odontologico/">RDC 1002/2025</a><a href="/projeto-vigilancia-sanitaria-clinica-estetica/">Estética</a></nav><div class="footer-bottom"><span>© <span id="year"></span> Laís Abreu Arquitetura LTDA, CNPJ 53.427.967/0001-10, Regulariza Saúde, CAU nº A263615-8</span><span>Contato via WhatsApp, <a href="/privacidade.html">Política de Privacidade</a>, <button type="button" class="link-btn" data-cookies>Gerenciar cookies</button></span></div></div></footer>'''
FOOTER_LP = '''<footer class="footer"><div class="wrap"><div class="footer-bottom" style="margin-top:0;border-top:0;padding-top:0"><span>© <span id="year"></span> Laís Abreu Arquitetura LTDA, CNPJ 53.427.967/0001-10, Regulariza Saúde, CAU nº A263615-8</span><span><a href="/privacidade.html">Política de Privacidade</a>, <button type="button" class="link-btn" data-cookies>Gerenciar cookies</button></span></div></div></footer>'''

def jsonld(pg, url):
    graph = [
      {'@type': 'WebPage', '@id': url + '#pagina', 'url': url, 'name': pg['title'], 'description': pg['desc'], 'inLanguage': 'pt-BR',
       'isPartOf': {'@id': SITE + '/#negocio'}, 'about': {'@id': url + '#servico'}},
      {'@type': 'BreadcrumbList', '@id': url + '#trilha', 'itemListElement': [
         {'@type': 'ListItem', 'position': 1, 'name': 'Início', 'item': SITE + '/'},
         {'@type': 'ListItem', 'position': 2, 'name': pg['crumb'], 'item': url}]},
      {'@type': 'Service', '@id': url + '#servico', 'name': pg['service'], 'description': pg['service_desc'], 'url': url,
       'provider': {'@id': SITE + '/#negocio'}, 'areaServed': {'@type': 'Country', 'name': 'Brasil'}},
      {'@type': 'FAQPage', '@id': url + '#faq', 'mainEntity': [
         {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in pg['faq']]},
    ]
    return json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False, separators=(',', ':'))

# Mini-formulário da página de anúncio: só monta a mensagem e abre o WhatsApp (nada vai a servidor), como o da home.
UFS = 'AC AL AP AM BA CE DF ES GO MA MT MS MG PA PB PR PE PI RJ RN RS RO RR SC SP SE TO'.split()
SITUACOES = ['Já tenho licença sanitária, de antes de 2025', 'Nunca regularizei', 'Estou abrindo a clínica', 'Recebi exigência da Vigilância Sanitária']
LP_SCRIPT = r'''<script>
(function () {
  var f = document.getElementById('leadForm'), st = document.getElementById('formStatus');
  f.addEventListener('submit', function (e) {
    e.preventDefault(); st.className = 'form-status'; st.textContent = '';
    var d = new FormData(f), msg = [%ABRE%, '', 'Cidade/UF: ' + d.get('cidade').trim() + '/' + d.get('uf')];
    %SELS%.forEach(function (x) { msg.push(x[1] + ': ' + d.get(x[0])); });
    msg.push('Ref: ' + %REF%);
    window.rsTrack('click_whatsapp', { cta_location: 'formulario' });
    window.rsTrack('%TRACK%', { cta_location: 'formulario' });
    window.rsAbrirWa(msg.join('\n'), st);
  });
})();
</script>'''

def lp_selects(pg): return pg.get('form_selects', [('situacao', 'Situação', SITUACOES)])
def lp_script(pg):
    js = lambda v: json.dumps(v, ensure_ascii=False)
    return (LP_SCRIPT.replace('%TRACK%', pg['track']).replace('%ABRE%', js(pg['form_abre'])).replace('%REF%', js(pg['form_ref']))
            .replace('%SELS%', js([[i, l] for i, l, _ in lp_selects(pg)])))

def lp_form(pg):
    opts = lambda items: '<option value="">Selecione</option>' + ''.join(f'<option>{escape(i)}</option>' for i in items)
    return ('<form class="form lp-form" id="leadForm"><h2 class="serif" id="avaliacao">' + pg.get('form_h2', 'Pedir diagnóstico') + '</h2>'
            f'<p>{pg.get("form_intro", "Eu abro o WhatsApp com a mensagem pronta. Você envia a planta e as fotos na conversa.")}</p><div class="form-grid">'
            '<div class="field"><label for="cidade">Cidade *</label><input id="cidade" name="cidade" required maxlength="80" autocomplete="address-level2"></div>'
            f'<div class="field"><label for="uf">Estado *</label><select id="uf" name="uf" required>{opts(UFS)}</select></div>'
            + ''.join(f'<div class="field full"><label for="{i}">{l} *</label><select id="{i}" name="{i}" required>{opts(o)}</select></div>' for i, l, o in lp_selects(pg)) + '</div>'
            '<label class="privacy"><input type="checkbox" id="privacidade" required><span>Li a <a href="/privacidade.html" target="_blank" rel="noopener">Política de Privacidade</a> e concordo em abrir o WhatsApp com estes dados. *</span></label>'
            f'<button class="btn btn-accent form-submit" type="submit">{pg.get("form_btn", "Pedir diagnóstico no WhatsApp")}</button>'
            f'<p class="form-hint">{pg.get("form_hint", "A primeira conversa é sem compromisso. O diagnóstico técnico é pago, com valor combinado por escrito antes de começar. O WhatsApp abre com a mensagem pronta: você confere e toca em Enviar, e manda a planta e as fotos na conversa.")}</p>'
            '<noscript><p class="form-hint">Sem JavaScript, este formulário não abre o WhatsApp. ' + wa_link('text-link', 'Fale direto pelo WhatsApp', pg, 'formulario-sem-js') + '</p></noscript>'
            '<div id="formStatus" class="form-status" role="status" aria-live="polite"></div></form>')

# Primeira tela da página de anúncio: título e texto, formulário ao lado, quem assina e os passos.
def lp_hero(pg):
    steps = ''.join(f'<li>{x}</li>' for x in pg['steps'])
    return ('<section class="page-hero lp-hero"><div class="wrap lp-grid">'
            f'<div class="lp-intro"><h1 class="serif">{pg["h1"]}</h1><p class="lp-lead">{pg["nugget"]}</p>'
            + wa_link('btn btn-accent lp-hero-cta', pg['cta1'], pg, 'topo') + (f'<p class="lp-hero-micro">{pg["hero_micro"]}</p>' if pg.get('hero_micro') else '') + '</div>'
            + (f'<script>(function(){{var v={json.dumps(pg["hero_var"], ensure_ascii=False)}[new URLSearchParams(location.search).get("utm_content")];if(!v)return;var i=document.currentScript.previousElementSibling;i.querySelector("h1").textContent=v[0];i.querySelector(".lp-lead").textContent=v[1];}})();</script>' if pg.get('hero_var') else '')
            + f'{lp_form(pg)}'
            '<div class="lp-proof"><div class="lp-cred"><img src="/assets/img/lais-abreu-480.webp" alt="Laís Abreu" width="76" height="76">'
            '<div><span>Quem assina o projeto</span><b>Laís Abreu, arquiteta · CAU A263615&#8209;8</b><span>Pós-graduação em Arquitetura Hospitalar, Albert Einstein (2022)</span></div></div>'
            f'<ol class="lp-steps">{steps}</ol></div></div></section>')

# Cartões "vale para o seu caso?": cada um abre o WhatsApp com a situação escrita.
def lp_cards(pg):
    if not pg.get('cards'): return ''
    h2, items, nota = pg['cards']
    cards = ''.join(wa_link('problem', f'<p>{t}</p><p class="problem-note">{d}</p><span class="problem-go">Falar sobre o meu caso</span>', pg, 'situacao', f"Olá! Vim pelo site do Regulariza Saúde. {m} Quero enviar a planta.\nRef: {pg['form_ref']}\n\nCidade/UF: ")
                    for t, d, m in items)
    return f'<section class="section prose-section"><div class="wrap"><h2 class="serif" id="{slug(h2)}">{h2}</h2><div class="problem-list lp-cards">{cards}</div><p class="lp-cards-note">{nota}</p></div></section>'

def render(pg):
    url = f'{SITE}/{pg["slug"]}/'
    short = pg.get('cta_short', 'Pedir diagnóstico')  # rótulo curto do botão do cabeçalho, do menu e do botão flutuante
    secs = []
    for i, s in enumerate(pg['sections']):
        h2, body = s[0], s[1]
        secs.append(f'<section class="section prose-section"><div class="wrap"><div class="prose"><h2 class="serif" id="{slug(h2)}">{h2}</h2>{body}</div></div></section>')
        if len(s) > 2 and s[2] == 'cta':
            secs.append(f'<section class="cta-band"><div class="wrap"><p class="cta-band-text">{pg["cta_mid"]}.</p>{wa_link("btn btn-accent", pg.get("cta_mid_btn", "Pedir diagnóstico pelo WhatsApp"), pg, "meio")}</div></section>')
    toc = ''.join(f'<li><a href="#{slug(x[0])}">{x[0]}</a></li>' for x in pg['sections']) + '<li><a href="#faq">Perguntas frequentes</a></li>'
    faq = ''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in pg['faq'])
    related = ''.join(f'<li><a href="{u}">{t}</a></li>' for t, u in pg['related'])
    sources = ''.join(f'<li><a href="{u}" rel="noopener" target="_blank">{t}</a></li>' for t, u in pg['sources'])
    return f'''<!doctype html>
<!-- Gerado por tools/gerar-paginas.py: edite lá, não aqui. -->
<html lang="pt-BR" data-page="{pg['id']}">
<head>
  <meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(pg['title'])}</title>
  <meta name="description" content="{escape(pg['desc'])}">
  <link rel="canonical" href="{url}">
  <meta name="robots" content="{pg.get('robots', 'index,follow,max-image-preview:large')}">
  <meta name="theme-color" content="#F3F0E8">
  <meta name="author" content="Laís Abreu Arquitetura">
  <meta property="og:locale" content="pt_BR"><meta property="og:type" content="website">
  <meta property="og:title" content="{escape(pg['title'])}"><meta property="og:description" content="{escape(pg['desc'])}">
  <meta property="og:url" content="{url}"><meta property="og:site_name" content="Regulariza Saúde">
  <meta property="og:image" content="{SITE}/assets/og-image.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="Regulariza Saúde — arquitetura que viabiliza a saúde">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="icon" href="/favicon.ico" sizes="48x48">
  <link rel="preload" href="/assets/fonts/poppins-latin-500-normal.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="/assets/fonts/source-sans-3-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="/assets/css/style.css">
  <script type="application/ld+json">{jsonld(pg, url)}</script>
</head>
<body>
<a class="skip-link" href="#conteudo">Pular para o conteúdo</a>
{(HEADER_LP if pg.get("form") else HEADER).format(cta=wa_link("btn btn-primary whatsapp-link-header", short, pg, "cabecalho"), short=short)}
<main id="conteudo">
{lp_hero(pg) if pg.get('form') else f'''<section class="page-hero"><div class="wrap">
<nav class="crumbs" aria-label="Você está em"><ol><li><a href="/">Início</a></li><li aria-current="page">{pg['crumb']}</li></ol></nav>
<h1 class="serif">{pg['h1']}</h1>
<p class="nugget">{pg['nugget']}</p>
<div class="hero-actions">{wa_link("btn btn-accent", pg["cta1"] + "", pg, "topo")}</div>
<p class="micro-note">{pg.get("micro", "Atendimento em todo o Brasil.")}</p>
</div></section>'''}
<div class="wrap page-body{' page-body-solo' if pg.get('form') else ''}"><div class="page-main">
{lp_cards(pg)}{''.join(secs)}
<section class="section prose-section" id="faq"><div class="wrap"><div class="prose"><h2 class="serif">Perguntas frequentes</h2><div class="faq-list">{faq}</div></div></div></section>
<section class="section prose-section"><div class="wrap"><div class="prose"><h2 class="serif">Quem assina o projeto</h2>{p(pg.get('autor', AUTOR))}{'' if pg.get('form') else f'<h3>Veja também</h3><ul class="related">{related}</ul>'}<h3>Fontes oficiais consultadas</h3><ul class="sources">{sources}</ul>{p(f"Conteúdo informativo, revisado em {REVISADO}. As exigências variam conforme a atividade, o município e o estado e podem mudar: confirme sempre com a Vigilância Sanitária do seu município. Este texto não substitui a orientação do órgão sanitário nem garante aprovação, prazo ou licença.")}</div></div></section>
</div>
{"" if pg.get("form") else '<aside class="page-aside" aria-label="Nesta página"><div class="aside-card"><p class="aside-title">Nesta página</p><ol>' + toc + '</ol>' + wa_link("btn btn-accent", pg["cta1"] + "", pg, "lateral") + '</div></aside>'}</div>
<section class="cta-section" id="contato"><div class="wrap cta-final"><h2 class="serif">{pg.get('final_h2', 'Converse sobre a situação do seu projeto.')}</h2><p>{pg.get('final_p', 'Informe o tipo de estabelecimento, a cidade e a situação atual. Na primeira conversa entendo o seu cenário, sem compromisso, para indicar o melhor caminho.')}</p>{wa_link("btn btn-accent", pg["cta_end"] + "", pg, "final")}</div></section>
</main>
{FOOTER_LP if pg.get('form') else FOOTER}
{wa_link("btn btn-primary floating-cta", short, pg, "flutuante").replace('<a ', f'<a aria-label="{short} pelo WhatsApp" ', 1)}
<script src="/assets/js/config.js"></script><script src="/assets/js/track.js"></script><script src="/assets/js/page.js"></script>{lp_script(pg) if pg.get('form') else ''}
</body>
</html>
'''

if __name__ == '__main__':
    for pg in PAGES:
        d = ROOT / pg['slug']; d.mkdir(parents=True, exist_ok=True)
        (d / 'index.html').write_text(render(pg), encoding='utf-8')
        print('gerado', pg['slug'] + '/index.html')
