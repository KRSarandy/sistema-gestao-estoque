# Sistema de Gestão de Estoque

Sistema em Python para **controle de inventário** com cadastro de produtos, registro de **entrada/saída** e relatório de baixo estoque, usando **MySQL** como banco de dados.

## 🛠️ Tecnologias

- Python 3
- MySQL 8
- `mysql-connector-python`

## 📁 Estrutura

```
sistema-gestao-estoque/
├── estoque.py        # Aplicação principal (CLI)
├── schema.sql        # Script de criação do banco e tabelas
├── requirements.txt  # Dependências
└── README.md
```

## 🚀 Como executar

### 1. Instale as dependências

```bash
pip install -r requirements.txt
```

### 2. Crie o banco de dados

```bash
mysql -u root -p < schema.sql
```

### 3. Configure a conexão (opcional)

Por padrão o sistema usa `localhost`, usuário `root`, senha vazia e banco `gestao_estoque`. Para personalizar, use variáveis de ambiente:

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

> Se o banco ainda não existir, o sistema cria as tabelas automaticamente na primeira execução.

## ✨ Funcionalidades

| Opção | Descrição |
| ----- | --------- |
| 1 | Adicionar produto |
| 2 | Listar produtos |
| 3 | Buscar produto por nome/categoria |
| 4 | Atualizar produto |
| 5 | Remover produto |
| 6 | Registrar movimentação (entrada/saída) |
| 7 | Ver últimas movimentações |
| 8 | Relatório de baixo estoque |
| 0 | Sair |

---

Desenvolvido por [Kauã Rocha Sarandy](https://github.com/KRSarandy).