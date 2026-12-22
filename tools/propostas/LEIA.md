# Propostas comerciais

Cada arquivo `.json` desta pasta vira uma página: `ABC.json` é publicado em `regularizasaudearq.com.br/proposta/ABC/`.

## Antes de enviar uma proposta

1. No bloco `condicoes`, preencha validade, pagamento, prazo e início. Campo vazio aparece como "A definir na contratação".
2. No bloco `projeto`, o campo `contratante` é opcional. Preenchido, ele aparece na abertura e nas condições.
3. Confira a data em `normas.revisado` e se a decisão judicial descrita em `normas.alerta` continua valendo.

## Nova proposta

1. Duplique um `.json` e dê um nome novo, só com letras minúsculas, números e hífens. Termine com alguns caracteres aleatórios (`-k7m2`), para o endereço de um cliente não ser deduzido por outro.
2. Troque o bloco `projeto`. Os textos que usam `{{cidade}}` e `{{estabelecimento}}` se atualizam sozinhos.
3. Refaça o bloco `normas`: ele vale para o município e a atividade pesquisados. Nunca reaproveite sem conferir.
4. Revise `hero`, `contexto`, `desafio`, `escopo` e `investimento`.
5. Para tirar a foto, deixe `imagem.arquivo` vazio.

Os três valores de cada linha da tabela seguem a ordem das modalidades: `true` (incluído), `false` (não incluído) ou um texto.

O desenho da planta é de uma clínica odontológica de 200 m² com 100 m² de ampliação. Para outra tipologia ou outra proporção de área, ele precisa ser refeito em `tools/gerar-propostas.py`.

## Publicar

A Netlify gera as páginas a cada publicação do branch `main`. Para ver antes, na raiz do repositório:

    python3 tools/gerar-propostas.py
    python3 tools/checar.py
    python3 -m http.server 8000

## Privacidade

As páginas ficam fora do Google e do sitemap, mas não têm senha: quem tem o link abre. Enquanto este repositório for público, tudo o que está no `.json` também é público no GitHub. Não coloque aqui nome de cliente ou de clínica antes de tornar o repositório privado.
