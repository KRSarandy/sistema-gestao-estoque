#!/usr/bin/env python3
"""estoque.py — Sistema de Gestão de Estoque integrado ao MySQL.

Operações: Cadastrar, Listar, Atualizar e Deletar produtos e fornecedores,
além do controle de entradas e saídas de mercadorias.

Configuração via variáveis de ambiente (com padrões):
    DB_HOST, DB_USER, DB_PASSWORD, DB_NAME

Uso:
    pip install mysql-connector-python
    python3 estoque.py
"""

import os
import sys
from decimal import Decimal

import mysql.connector
from mysql.connector import Error

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "gestao_estoque"),
}


def conectar() -> "mysql.connector.MySQLConnection":
    """Estabelece a conexão com o MySQL."""
    try:
        return mysql.connector.connect(**DB_CONFIG)
    except Error as erro:
        sys.exit(f"✖ Erro ao conectar ao MySQL: {erro}")


def criar_tabelas(conn) -> None:
    """Cria as tabelas caso não existam (compatível com schema.sql)."""
    sentencas = [
        """CREATE TABLE IF NOT EXISTS fornecedores (
             id INT AUTO_INCREMENT PRIMARY KEY,
             nome VARCHAR(120) NOT NULL,
             cnpj VARCHAR(18) UNIQUE,
             email VARCHAR(120),
             telefone VARCHAR(20),
             endereco VARCHAR(255)
           )""",
        """CREATE TABLE IF NOT EXISTS produtos (
             id INT AUTO_INCREMENT PRIMARY KEY,
             nome VARCHAR(120) NOT NULL,
             descricao VARCHAR(255),
             categoria VARCHAR(60),
             quantidade INT NOT NULL DEFAULT 0,
             preco_custo DECIMAL(10,2) NOT NULL DEFAULT 0.00,
             preco_venda DECIMAL(10,2) NOT NULL DEFAULT 0.00,
             fornecedor_id INT,
             CONSTRAINT fk_produto_fornecedor
               FOREIGN KEY (fornecedor_id) REFERENCES fornecedores(id) ON DELETE SET NULL
           )""",
        """CREATE TABLE IF NOT EXISTS entradas (
             id INT AUTO_INCREMENT PRIMARY KEY,
             produto_id INT NOT NULL,
             fornecedor_id INT,
             quantidade INT NOT NULL,
             valor_unitario DECIMAL(10,2) NOT NULL DEFAULT 0.00,
             observacao VARCHAR(255),
             CONSTRAINT fk_entrada_produto
               FOREIGN KEY (produto_id) REFERENCES produtos(id) ON DELETE CASCADE
           )""",
        """CREATE TABLE IF NOT EXISTS saidas (
             id INT AUTO_INCREMENT PRIMARY KEY,
             produto_id INT NOT NULL,
             quantidade INT NOT NULL,
             valor_unitario DECIMAL(10,2) NOT NULL DEFAULT 0.00,
             observacao VARCHAR(255),
             CONSTRAINT fk_saida_produto
               FOREIGN KEY (produto_id) REFERENCES produtos(id) ON DELETE CASCADE
           )""",
    ]
    with conn.cursor() as cursor:
        for sql in sentencas:
            cursor.execute(sql)
    conn.commit()


def ler_int(mensagem: str, padrao: int = 0) -> int:
    try:
        return int(input(mensagem) or padrao)
    except ValueError:
        return padrao


def ler_decimal(mensagem: str, padrao: str = "0") -> Decimal:
    try:
        return Decimal(input(mensagem) or padrao)
    except Exception:
        return Decimal(padrao)


def ler_texto(mensagem: str, padrao: str = "") -> str:
    return input(mensagem).strip() or padrao


# ══════════════════════ FORNECEDORES ══════════════════════

def cadastrar_fornecedor(conn) -> None:
    print("\n── Novo fornecedor ──")
    nome = ler_texto("Nome: ")
    if not nome:
        print("✖ Nome é obrigatório.")
        return
    cnpj = ler_texto("CNPJ: ")
    email = ler_texto("E-mail: ")
    telefone = ler_texto("Telefone: ")
    endereco = ler_texto("Endereço: ")

    sql = "INSERT INTO fornecedores (nome, cnpj, email, telefone, endereco) VALUES (%s, %s, %s, %s, %s)"
    with conn.cursor() as cursor:
        cursor.execute(sql, (nome, cnpj, email, telefone, endereco))
        conn.commit()
        print(f"✔ Fornecedor '{nome}' cadastrado (ID {cursor.lastrowid}).")


def listar_fornecedores(conn) -> list:
    with conn.cursor() as cursor:
        cursor.execute("SELECT id, nome, cnpj, email, telefone FROM fornecedores ORDER BY nome")
        fornecedores = cursor.fetchall()

    if not fornecedores:
        print("\nℹ Nenhum fornecedor cadastrado.")
        return []

    print("\n── Fornecedores ──")
    print(f"{'ID':<4} {'Nome':<30} {'CNPJ':<20} {'Contato'}")
    print("-" * 70)
    for fid, nome, cnpj, email, telefone in fornecedores:
        contato = telefone or email or "-"
        print(f"{fid:<4} {nome[:29]:<30} {(cnpj or '-'):<20} {contato}")
    return fornecedores


# ══════════════════════ PRODUTOS ══════════════════════

def cadastrar_produto(conn) -> None:
    print("\n── Novo produto ──")
    nome = ler_texto("Nome: ")
    if not nome:
        print("✖ Nome é obrigatório.")
        return
    descricao = ler_texto("Descrição: ")
    categoria = ler_texto("Categoria: ")
    quantidade = ler_int("Quantidade: ")
    preco_custo = ler_decimal("Preço de custo (R$): ")
    preco_venda = ler_decimal("Preço de venda (R$): ")

    fornecedor_id = None
    if listar_fornecedores(conn):
        resposta = ler_texto("Fornecedor (ID ou vazio para nenhum): ")
        if resposta.isdigit():
            fornecedor_id = int(resposta)

    sql = """INSERT INTO produtos (nome, descricao, categoria, quantidade, preco_custo, preco_venda, fornecedor_id)
             VALUES (%s, %s, %s, %s, %s, %s, %s)"""
    with conn.cursor() as cursor:
        cursor.execute(sql, (nome, descricao, categoria, quantidade, preco_custo, preco_venda, fornecedor_id))
        conn.commit()
        print(f"✔ Produto '{nome}' cadastrado (ID {cursor.lastrowid}).")


def listar_produtos(conn, filtro: str = "") -> list:
    sql = """SELECT p.id, p.nome, p.categoria, p.quantidade, p.preco_venda, f.nome
             FROM produtos p LEFT JOIN fornecedores f ON f.id = p.fornecedor_id"""
    params = ()
    if filtro:
        sql += " WHERE p.nome LIKE %s OR p.categoria LIKE %s"
        params = (f"%{filtro}%", f"%{filtro}%")
    sql += " ORDER BY p.nome"

    with conn.cursor() as cursor:
        cursor.execute(sql, params)
        produtos = cursor.fetchall()

    if not produtos:
        print("\nℹ Nenhum produto encontrado.")
        return []

    print("\n── Estoque ──")
    print(f"{'ID':<4} {'Produto':<26} {'Categoria':<14} {'Qtd':>5} {'Venda':>9}  Fornecedor")
    print("-" * 88)
    for pid, nome, categoria, quantidade, preco_venda, fornecedor in produtos:
        print(f"{pid:<4} {nome[:25]:<26} {(categoria or ''):<14} {quantidade:>5} {preco_venda:>9.2f}  {fornecedor or '-'}")
    return produtos


def buscar_produto(conn, pid: int):
    with conn.cursor() as cursor:
        cursor.execute("SELECT id, nome, descricao, categoria, quantidade, preco_custo, preco_venda, fornecedor_id FROM produtos WHERE id=%s", (pid,))
        return cursor.fetchone()


def atualizar_produto(conn) -> None:
    listar_produtos(conn)
    pid = ler_int("\nID do produto a atualizar: ")
    atual = buscar_produto(conn, pid)
    if not atual:
        print("✖ Produto não encontrado.")
        return

    dados = {
        "nome": ler_texto(f"Nome [{atual[1]}]: ", atual[1]),
        "descricao": ler_texto(f"Descrição [{atual[2]}]: ", atual[2] or ""),
        "categoria": ler_texto(f"Categoria [{atual[3]}]: ", atual[3] or ""),
        "quantidade": ler_int(f"Quantidade [{atual[4]}]: ", atual[4]),
        "preco_custo": ler_decimal(f"Preço de custo [{atual[5]}]: ", str(atual[5])),
        "preco_venda": ler_decimal(f"Preço de venda [{atual[6]}]: ", str(atual[6])),
        "fornecedor_id": atual[7],
    }

    resposta = ler_texto(f"Fornecedor (ID atual: {atual[7] or 'nenhum'}): ")
    if resposta.isdigit():
        dados["fornecedor_id"] = int(resposta)

    sql = """UPDATE produtos SET nome=%s, descricao=%s, categoria=%s, quantidade=%s,
             preco_custo=%s, preco_venda=%s, fornecedor_id=%s WHERE id=%s"""
    with conn.cursor() as cursor:
        cursor.execute(sql, (dados["nome"], dados["descricao"], dados["categoria"], dados["quantidade"],
                             dados["preco_custo"], dados["preco_venda"], dados["fornecedor_id"], pid))
        conn.commit()
        print(f"✔ Produto {pid} atualizado.")


def deletar_produto(conn) -> None:
    listar_produtos(conn)
    pid = ler_int("\nID do produto a deletar: ")
    if not buscar_produto(conn, pid):
        print("✖ Produto não encontrado.")
        return
    if ler_texto(f"Confirmar exclusão do produto {pid}? (s/N): ").lower() != "s":
        print("Operação cancelada.")
        return

    with conn.cursor() as cursor:
        cursor.execute("DELETE FROM produtos WHERE id=%s", (pid,))
        conn.commit()
        print(f"✔ Produto {pid} deletado.")


# ══════════════════════ ENTRADAS E SAÍDAS ══════════════════════

def registrar_entrada(conn) -> None:
    listar_produtos(conn)
    pid = ler_int("\nID do produto: ")
    if not buscar_produto(conn, pid):
        print("✖ Produto não encontrado.")
        return
    quantidade = ler_int("Quantidade: ")
    if quantidade <= 0:
        print("✖ Quantidade deve ser maior que zero.")
        return
    valor = ler_decimal("Valor unitário (R$): ")
    obs = ler_texto("Observação: ")

    with conn.cursor() as cursor:
        cursor.execute("UPDATE produtos SET quantidade = quantidade + %s WHERE id=%s", (quantidade, pid))
        cursor.execute("INSERT INTO entradas (produto_id, quantidade, valor_unitario, observacao) VALUES (%s, %s, %s, %s)",
                       (pid, quantidade, valor, obs))
        conn.commit()
        print(f"✔ Entrada de {quantidade} unidade(s) registrada.")


def registrar_saida(conn) -> None:
    listar_produtos(conn)
    pid = ler_int("\nID do produto: ")
    atual = buscar_produto(conn, pid)
    if not atual:
        print("✖ Produto não encontrado.")
        return
    quantidade = ler_int("Quantidade: ")
    if quantidade <= 0:
        print("✖ Quantidade deve ser maior que zero.")
        return
    if quantidade > atual[4]:
        print(f"✖ Estoque insuficiente (disponível: {atual[4]}).")
        return
    valor = ler_decimal("Valor unitário (R$): ")
    obs = ler_texto("Observação: ")

    with conn.cursor() as cursor:
        cursor.execute("UPDATE produtos SET quantidade = quantidade - %s WHERE id=%s", (quantidade, pid))
        cursor.execute("INSERT INTO saidas (produto_id, quantidade, valor_unitario, observacao) VALUES (%s, %s, %s, %s)",
                       (pid, quantidade, valor, obs))
        conn.commit()
        print(f"✔ Saída de {quantidade} unidade(s) registrada.")


def relatorio_baixo_estoque(conn) -> None:
    limite = 5
    with conn.cursor() as cursor:
        cursor.execute("SELECT id, nome, quantidade FROM produtos WHERE quantidade <= %s ORDER BY quantidade", (limite,))
        itens = cursor.fetchall()

    if not itens:
        print(f"\n✔ Nenhum produto com estoque menor ou igual a {limite}.")
        return
    print(f"\n── Produtos com baixo estoque (≤ {limite}) ──")
    for pid, nome, quantidade in itens:
        print(f"  ⚠ {nome} — {quantidade} unidade(s)")


# ══════════════════════ MENU ══════════════════════

def menu() -> None:
    conn = conectar()
    criar_tabelas(conn)

    opcoes = {
        "1": ("Cadastrar produto", lambda: cadastrar_produto(conn)),
        "2": ("Listar produtos", lambda: listar_produtos(conn)),
        "3": ("Buscar produto", lambda: listar_produtos(conn, ler_texto("Buscar por nome/categoria: "))),
        "4": ("Atualizar produto", lambda: atualizar_produto(conn)),
        "5": ("Deletar produto", lambda: deletar_produto(conn)),
        "6": ("Registrar entrada", lambda: registrar_entrada(conn)),
        "7": ("Registrar saída", lambda: registrar_saida(conn)),
        "8": ("Relatório de baixo estoque", lambda: relatorio_baixo_estoque(conn)),
        "9": ("Cadastrar fornecedor", lambda: cadastrar_fornecedor(conn)),
        "0": ("Sair", None),
    }

    try:
        while True:
            print("\n" + "═" * 48)
            print("  SISTEMA DE GESTÃO DE ESTOQUE")
            print("═" * 48)
            for chave, (descricao, _) in opcoes.items():
                print(f"  {chave} — {descricao}")
            print("═" * 48)

            escolha = input("Opção: ").strip()
            if escolha not in opcoes:
                print("✖ Opção inválida.")
                continue
            acao = opcoes[escolha][1]
            if acao is None:
                print("👋 Encerrando o sistema. Até logo!")
                break
            acao()
    finally:
        conn.close()


if __name__ == "__main__":
    menu()
