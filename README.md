# Sistema de Gestão de Estoque

Sistema completo de controle de estoque integrado ao **MySQL**, com gerenciamento de **produtos**, **fornecedores** e registro de **entradas** e **saídas** de mercadorias.

## 🛠️ Tecnologias

- **Python 3**
- **MySQL 8**
- `mysql-connector-python`

## 🗄️ Modelagem do Banco de Dados

O banco `gestao_estoque` é formado por 4 tabelas:

```
fornecedores 1 ──── N produtos 1 ──── N entradas
                    └────── 1 ──── N saidas
```

| Tabela | Descrição |
| ------ | --------- |
| `fornecedores` | Dados dos fornecedores (nome, CNPJ, contato) |
| `produtos` | Itens em estoque com preço de custo/venda e vínculo com fornecedor |
| `entradas` | Movimentações de reposição (aumenta o estoque) |
| `saidas` | Movimentações de venda/uso (diminui o estoque) |

**Relacionamentos:**
- `produtos.fornecedor_id` → `fornecedores.id` (ON DELETE SET NULL)
- `entradas.produto_id` → `produtos.id` (ON DELETE CASCADE)
- `saidas.produto_id` → `produtos.id` (ON DELETE CASCADE)

O `schema.sql` cria o banco, as tabelas, índices de busca e dados de exemplo.

## 🚀 Como executar

### 1. Crie o banco de dados

```bash
mysql -u root -p < schema.sql
```

### 2. Instale a dependência

```bash
pip install mysql-connector-python
```

### 3. Configure a conexão (opcional)

Padrões: `localhost`, usuário `root`, senha vazia, banco `gestao_estoque`.

```bash
export DB_HOST=localhost
export DB_USER=root
export DB_PASSWORD=sua_senha
export DB_NAME=gestao_estoque
```

### 4. Execute

```bash
python3 estoque.py
```

> Se o banco ainda não existir, o próprio `estoque.py` cria as tabelas automaticamente.

## ✨ Funcionalidades

| Opção | Ação |
| ----- | ---- |
| 1 | Cadastrar produto |
| 2 | Listar produtos |
| 3 | Buscar produto |
| 4 | Atualizar produto |
| 5 | Deletar produto |
| 6 | Registrar entrada (aumenta estoque) |
| 7 | Registrar saída (diminui estoque) |
| 8 | Relatório de baixo estoque |
| 9 | Cadastrar fornecedor |
| 0 | Sair |

## 📁 Estrutura

```
gestao-estoque/
├── schema.sql       # Script de criação do banco (modelagem completa)
├── estoque.py       # CRUD completo integrado ao MySQL
└── README.md
```

---

Desenvolvido por [Kauã Rocha Sarandy](https://github.com/KRSarandy).