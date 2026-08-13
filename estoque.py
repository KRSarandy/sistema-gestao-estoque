#!/usr/bin/env python3
"""Sistema de Gestão de Estoque — CRUD de produtos e controle de entrada/saída.

Uso:
    python3 estoque.py

Configuração via variáveis de ambiente (com padrões):
    DB_HOST, DB_USER, DB_PASSWORD, DB_NAME
"""

import os
import sys

import mysql.connector
from mysql.connector import Error

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "gestao_estoque"),
}


def conectar() -> "mysql.connector.MySQLConnection":
    """Estabelece conexão com o banco de dados."""
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except Error as erro:
        sys.exit(f"✖ Erro ao conectar ao MySQL: {erro}")


def executar_script_schema(conn) -> None:
    """Cria o schema caso o banco ainda não exista."""
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS produtos (
                  id INT AUTO_INCREMENT PRIMARY KEY,
                  nome VARCHAR(120) NOT NULL,
                  descricao VARCHAR(255),
                  categoria VARCHAR(60),
                  quantidade INT NOT NULL DEFAULT 0,
                  preco DECIMAL(10, 2) NOT NULL DEFAULT 0.00,
                  criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                  atualizado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
                )
                """
            )
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS movimentacoes (
                  id INT AUTO_INCREMENT PRIMARY KEY,
                  produto_id INT NOT NULL,
                  tipo ENUM('entrada', 'saida') NOT NULL,
                  quantidade INT NOT NULL,
                  observacao VARCHAR(255),
                  movimentado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                  FOREIGN KEY (produto_id) REFERENCES produtos(id) ON DELETE CASCADE
                )
                """
            )
        conn.commit()
    except Error as erro:
        sys.exit(f"✖ Erro ao criar o schema: {erro}")


# ───────────────────────── Operações de produtos ─────────────────────────

def adicionar_produto(conn) -> None:
    print("\n── Novo produto ──")
    nome = input("Nome: ").strip()
    if not nome:
        print("✖ Nome é obrigatório.")
        return
    descricao = input("Descrição: ").strip()
    categoria = input("Categoria: ").strip()
    try:
        quantidade = int(input("Quantidade inicial: ") or 0)
        preco = float(input("Preço unitário (R$): ") or 0)
    except ValueError:
        print("✖ Valores numéricos inválidos.")
        return

    sql = (
        "INSERT INTO produtos (nome, descricao, categoria, quantidade, preco) "
        "VALUES (%s, %s, %s, %s, %s)"
    )
    with conn.cursor() as cursor:
        cursor.execute(sql, (nome, descricao, categoria, quantidade, preco))
        conn.commit()
        print(f"✔ Produto '{nome}' cadastrado (ID {cursor.lastrowid}).")


def listar_produtos(conn, filtro: str = "") -> None:
    sql = "SELECT id, nome, categoria, quantidade, preco FROM produtos"
    params = ()
    if filtro:
        sql += " WHERE nome LIKE %s OR categoria LIKE %s"
        params = (f"%{filtro}%", f"%{filtro}%")
    sql += " ORDER BY nome"

    with conn.cursor() as cursor:
        cursor.execute(sql, params)
        produtos = cursor.fetchall()

    if not produtos:
        print("\nℹ Nenhum produto encontrado.")
        return

    print("\n── Estoque ──")
    print(f"{'ID':<4} {'Nome':<28} {'Categoria':<16} {'Qtd':>5} {'Preço':>9}")
    print("-" * 68)
    for pid, nome, categoria, quantidade, preco in produtos:
        print(f"{pid:<4} {nome[:27]:<28} {(categoria or ''):<16} {quantidade:>5} {preco:>9.2f}")
    print(f"\nTotal: {len(produtos)} produto(s).")


def buscar_produto_por_id(conn, pid: int):
    with conn.cursor() as cursor:
        cursor.execute("SELECT id, nome, descricao, categoria, quantidade, preco FROM produtos WHERE id = %s", (pid,))
        return cursor.fetchone()


def atualizar_produto(conn) -> None:
    listar_produtos(conn)
    try:
        pid = int(input("\nID do produto a atualizar: "))
    except ValueError:
        print("✖ ID inválido.")
        return

    atual = buscar_produto_por_id(conn, pid)
    if not atual:
        print("✖ Produto não encontrado.")
        return

    nome = input(f"Nome [{atual[1]}]: ").strip() or atual[1]
    descricao = input(f"Descrição [{atual[2]}]: ").strip() or atual[2]
    categoria = input(f"Categoria [{atual[3]}]: ").strip() or atual[3]
    try:
        quantidade = int(input(f"Quantidade [{atual[4]}]: ") or atual[4])
        preco = float(input(f"Preço [{atual[5]:.2f}]: ") or atual[5])
    except ValueError:
        print("✖ Valores numéricos inválidos.")
        return

    sql = (
        "UPDATE produtos SET nome=%s, descricao=%s, categoria=%s, quantidade=%s, preco=%s "
        "WHERE id=%s"
    )
    with conn.cursor() as cursor:
        cursor.execute(sql, (nome, descricao, categoria, quantidade, preco, pid))
        conn.commit()
        print(f"✔ Produto {pid} atualizado.")


def remover_produto(conn) -> None:
    listar_produtos(conn)
    try:
        pid = int(input("\nID do produto a remover: "))
    except ValueError:
        print("✖ ID inválido.")
        return

    if not buscar_produto_por_id(conn, pid):
        print("✖ Produto não encontrado.")
        return

    confirma = input(f"Confirmar remoção do produto {pid}? (s/N): ").strip().lower()
    if confirma != "s":
        print("Operação cancelada.")
        return

    with conn.cursor() as cursor:
        cursor.execute("DELETE FROM produtos WHERE id = %s", (pid,))
        conn.commit()
        print(f"✔ Produto {pid} removido.")


# ───────────────────────── Movimentações ─────────────────────────

def registrar_movimentacao(conn) -> None:
    listar_produtos(conn)
    try:
        pid = int(input("\nID do produto: "))
    except ValueError:
        print("✖ ID inválido.")
        return

    if not buscar_produto_por_id(conn, pid):
        print("✖ Produto não encontrado.")
        return

    tipo = input("Tipo (entrada/saida): ").strip().lower()
    if tipo not in ("entrada", "saida"):
        print("✖ Tipo deve ser 'entrada' ou 'saida'.")
        return

    try:
        quantidade = int(input("Quantidade: "))
        if quantidade <= 0:
            print("✖ Quantidade deve ser positiva.")
            return
    except ValueError:
        print("✖ Quantidade inválida.")
        return

    observacao = input("Observação: ").strip()

    with conn.cursor() as cursor:
        # Atualiza o saldo conforme o tipo de movimentação
        operador = "+" if tipo == "entrada" else "-"
        cursor.execute(
            f"UPDATE produtos SET quantidade = quantidade {operador} %s WHERE id = %s",
            (quantidade, pid),
        )
        cursor.execute(
            "INSERT INTO movimentacoes (produto_id, tipo, quantidade, observacao) VALUES (%s, %s, %s, %s)",
            (pid, tipo, quantidade, observacao),
        )
        conn.commit()
        print(f"✔ {tipo.title()} de {quantidade} unidade(s) registrada.")


def listar_movimentacoes(conn) -> None:
    sql = """
        SELECT m.id, p.nome, m.tipo, m.quantidade, m.observacao, m.movimentado_em
        FROM movimentacoes m
        JOIN produtos p ON p.id = m.produto_id
        ORDER BY m.movimentado_em DESC
        LIMIT 20
    """
    with conn.cursor() as cursor:
        cursor.execute(sql)
        movs = cursor.fetchall()

    if not movs:
        print("\nℹ Nenhuma movimentação registrada.")
        return

    print("\n── Últimas movimentações ──")
    print(f"{'ID':<4} {'Produto':<28} {'Tipo':<9} {'Qtd':>4} {'Quando':<20} Obs")
    print("-" * 80)
    for mid, nome, tipo, quantidade, observacao, quando in movs:
        print(f"{mid:<4} {nome[:27]:<28} {tipo:<9} {quantidade:>4} {str(quando):<20} {observacao or ''}")


def relatorio_baixo_estoque(conn) -> None:
    limite = 5
    sql = "SELECT id, nome, quantidade FROM produtos WHERE quantidade <= %s ORDER BY quantidade"
    with conn.cursor() as cursor:
        cursor.execute(sql, (limite,))
        itens = cursor.fetchall()

    if not itens:
        print(f"\n✔ Nenhum produto com quantidade menor ou igual a {limite}.")
        return

    print(f"\n── Produtos com baixo estoque (≤ {limite}) ──")
    for pid, nome, quantidade in itens:
        print(f"  ⚠ {nome} — {quantidade} unidade(s)")


# ───────────────────────── Menu principal ─────────────────────────

def menu() -> None:
    conn = conectar()
    executar_script_schema(conn)

    opcoes = {
        "1": ("Adicionar produto", lambda: adicionar_produto(conn)),
        "2": ("Listar produtos", lambda: listar_produtos(conn)),
        "3": ("Buscar produto", lambda: listar_produtos(conn, input("Buscar por nome/categoria: ").strip())),
        "4": ("Atualizar produto", lambda: atualizar_produto(conn)),
        "5": ("Remover produto", lambda: remover_produto(conn)),
        "6": ("Registrar movimentação", lambda: registrar_movimentacao(conn)),
        "7": ("Ver movimentações", lambda: listar_movimentacoes(conn)),
        "8": ("Relatório de baixo estoque", lambda: relatorio_baixo_estoque(conn)),
        "0": ("Sair", None),
    }

    try:
        while True:
            print("\n" + "═" * 44)
            print("  SISTEMA DE GESTÃO DE ESTOQUE")
            print("═" * 44)
            for chave, (descricao, _) in opcoes.items():
                print(f"  {chave} — {descricao}")
            print("═" * 44)

            escolha = input("Opção: ").strip()
            if escolha not in opcoes:
                print("✖ Opção inválida.")
                continue

            _, acao = opcoes[escolha]
            if acao is None:
                print("👋 Encerrando o sistema. Até logo!")
                break
            acao()
    finally:
        conn.close()


if __name__ == "__main__":
    menu()