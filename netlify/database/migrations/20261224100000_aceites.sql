-- Pedidos de aceite: cada linha é um código enviado ao e-mail do cliente. O código só existe aqui como hash.
CREATE TABLE codigos (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  proposta_id UUID NOT NULL REFERENCES propostas(id),
  versao INT NOT NULL,
  opcao INT NOT NULL,
  contratante TEXT NOT NULL,
  documento TEXT NOT NULL,
  codigo_hash TEXT NOT NULL,
  tentativas INT NOT NULL DEFAULT 0,
  criado_em TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX codigos_proposta ON codigos (proposta_id, criado_em);

-- Prova do aceite. O conteúdo aceito é a linha de mesma proposta e versão em versoes; conteudo_hash é o SHA-256 dela.
CREATE TABLE aceites (
  proposta_id UUID NOT NULL,
  versao INT NOT NULL,
  opcao INT NOT NULL,
  contratante TEXT NOT NULL,
  documento TEXT NOT NULL,
  email TEXT NOT NULL,
  declaracao TEXT NOT NULL,
  conteudo_hash TEXT NOT NULL,
  ip TEXT NOT NULL,
  navegador TEXT NOT NULL,
  aceito_em TIMESTAMPTZ NOT NULL DEFAULT now(),
  PRIMARY KEY (proposta_id, versao),
  FOREIGN KEY (proposta_id, versao) REFERENCES versoes (proposta_id, versao)
);
