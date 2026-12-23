-- Valores em centavos, dentro de dados. Conteúdo dos modelos e dados de clientes entram pelo painel, nunca por aqui: o repositório é público.
CREATE TABLE modelos (
  id TEXT PRIMARY KEY,
  nome TEXT NOT NULL,
  ordem INT NOT NULL,
  dados JSONB NOT NULL DEFAULT '{}',
  atualizado_em TIMESTAMPTZ NOT NULL DEFAULT now()
);
INSERT INTO modelos (id, nome, ordem) VALUES
  ('diagnostico-sanitario', 'Diagnóstico Sanitário', 1),
  ('revisao-documental', 'Revisão Documental', 2),
  ('arq-essencial', 'Arq Essencial (consultoria técnica simples)', 3),
  ('arq-prime', 'Arq Prime (consultoria técnica completa)', 4),
  ('pba', 'Projeto Básico de Arquitetura (PBA)', 5),
  ('regularizacao-sanitaria', 'Regularização Sanitária', 6);

CREATE TABLE numeracao (ano INT PRIMARY KEY, ultimo INT NOT NULL);

CREATE TABLE propostas (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  numero TEXT NOT NULL UNIQUE,
  slug TEXT NOT NULL UNIQUE,
  -- "expirada" não é gravada: é calculada pela validade.
  status TEXT NOT NULL DEFAULT 'rascunho' CHECK (status IN ('rascunho','enviada','visualizada','aguardando_aceite','aguardando_pagamento','pagamento_pendente','contratada','em_execucao','concluida','cancelada')),
  versao INT NOT NULL DEFAULT 1,
  revisao INT NOT NULL DEFAULT 1, -- sobe a cada gravação; impede que duas abas se sobrescrevam
  dados JSONB NOT NULL,
  arquivada BOOLEAN NOT NULL DEFAULT false,
  criada_em TIMESTAMPTZ NOT NULL DEFAULT now(),
  atualizada_em TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Cópia exata do que foi enviado ao cliente em cada versão.
CREATE TABLE versoes (
  proposta_id UUID NOT NULL REFERENCES propostas(id),
  versao INT NOT NULL,
  dados JSONB NOT NULL,
  enviada_em TIMESTAMPTZ NOT NULL DEFAULT now(),
  PRIMARY KEY (proposta_id, versao)
);

CREATE TABLE eventos (
  id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  proposta_id UUID NOT NULL REFERENCES propostas(id),
  tipo TEXT NOT NULL,
  versao INT NOT NULL,
  autor TEXT NOT NULL,
  criado_em TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX eventos_proposta ON eventos (proposta_id, id);
