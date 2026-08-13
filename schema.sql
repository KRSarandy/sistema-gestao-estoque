-- ============================================================
-- Schema do Sistema de Gestão de Estoque (MySQL)
-- Tabelas: fornecedores, produtos, entradas, saidas
-- ============================================================

CREATE DATABASE IF NOT EXISTS gestao_estoque
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE gestao_estoque;

-- ─────────────── FORNECEDORES ───────────────
CREATE TABLE IF NOT EXISTS fornecedores (
  id INT AUTO_INCREMENT PRIMARY KEY,
  nome VARCHAR(120) NOT NULL,
  cnpj VARCHAR(18) UNIQUE,
  email VARCHAR(120),
  telefone VARCHAR(20),
  endereco VARCHAR(255),
  criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ─────────────── PRODUTOS ───────────────
CREATE TABLE IF NOT EXISTS produtos (
  id INT AUTO_INCREMENT PRIMARY KEY,
  nome VARCHAR(120) NOT NULL,
  descricao VARCHAR(255),
  categoria VARCHAR(60),
  quantidade INT NOT NULL DEFAULT 0,
  preco_custo DECIMAL(10, 2) NOT NULL DEFAULT 0.00,
  preco_venda DECIMAL(10, 2) NOT NULL DEFAULT 0.00,
  fornecedor_id INT,
  criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  atualizado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  CONSTRAINT fk_produto_fornecedor
    FOREIGN KEY (fornecedor_id) REFERENCES fornecedores(id)
    ON DELETE SET NULL
);

-- ─────────────── ENTRADAS ───────────────
CREATE TABLE IF NOT EXISTS entradas (
  id INT AUTO_INCREMENT PRIMARY KEY,
  produto_id INT NOT NULL,
  fornecedor_id INT,
  quantidade INT NOT NULL,
  valor_unitario DECIMAL(10, 2) NOT NULL DEFAULT 0.00,
  observacao VARCHAR(255),
  entrada_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_entrada_produto
    FOREIGN KEY (produto_id) REFERENCES produtos(id) ON DELETE CASCADE,
  CONSTRAINT fk_entrada_fornecedor
    FOREIGN KEY (fornecedor_id) REFERENCES fornecedores(id) ON DELETE SET NULL
);

-- ─────────────── SAÍDAS ───────────────
CREATE TABLE IF NOT EXISTS saidas (
  id INT AUTO_INCREMENT PRIMARY KEY,
  produto_id INT NOT NULL,
  quantidade INT NOT NULL,
  valor_unitario DECIMAL(10, 2) NOT NULL DEFAULT 0.00,
  observacao VARCHAR(255),
  saida_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_saida_produto
    FOREIGN KEY (produto_id) REFERENCES produtos(id) ON DELETE CASCADE
);

-- ─────────────── ÍNDICES ───────────────
CREATE INDEX idx_produtos_nome ON produtos(nome);
CREATE INDEX idx_produtos_categoria ON produtos(categoria);
CREATE INDEX idx_entradas_produto ON entradas(produto_id);
CREATE INDEX idx_saidas_produto ON saidas(produto_id);

-- ─────────────── DADOS DE EXEMPLO (opcional) ───────────────
INSERT INTO fornecedores (nome, cnpj, email) VALUES
  ('Distribuidora Alfa Ltda', '12.345.678/0001-90', 'contato@alfa.com.br'),
  ('Tecnologia Beta SA', '98.765.432/0001-10', 'vendas@beta.com.br');

INSERT INTO produtos (nome, categoria, quantidade, preco_custo, preco_venda, fornecedor_id) VALUES
  ('Notebook', 'Informática', 10, 2500.00, 3200.00, 2),
  ('Cadeira Ergonômica', 'Móveis', 25, 400.00, 650.00, 1);
