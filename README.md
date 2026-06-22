# 🍕 Sistema de Gerenciamento de Pizzaria

API REST para gerenciamento de pedidos de uma pizzaria, desenvolvida com FastAPI, SQLAlchemy, MySQL, JWT e Argon2.

---

## 📋 Índice

- [Tecnologias](#tecnologias)
- [Estrutura do Projeto](#estrutura-do-projeto)
- [Como Rodar Localmente](#como-rodar-localmente)
- [Variáveis de Ambiente](#variáveis-de-ambiente)
- [Endpoints](#endpoints)
- [Autenticação](#autenticação)
- [Exemplos de Uso](#exemplos-de-uso)

---

## Tecnologias

- **Python 3.11+**
- **FastAPI** — framework web
- **SQLAlchemy** — ORM
- **Alembic** — migrations
- **MySQL** — banco de dados
- **JWT (python-jose)** — autenticação
- **Argon2 (passlib)** — hash de senhas
- **Pydantic** — validação de dados

---

## Estrutura do Projeto

```
sistema-pizzaria/
├── app/
│   ├── auth/
│   │   ├── auth_routes.py      # rotas de autenticação e usuários
│   │   └── order_routes.py     # rotas de pedidos
│   ├── database.py             # configuração do banco
│   ├── dependencies.py         # get_db e verificar_token
│   ├── main.py                 # instância do FastAPI
│   ├── models.py               # models SQLAlchemy
│   ├── schemas.py              # schemas Pydantic
│   └── seed.py                 # script para criar admin inicial
├── alembic/                    # migrations
├── .env                        # variáveis de ambiente (não sobe pro git)
├── .gitignore
└── requirements.txt
```

---

## Como Rodar Localmente

### 1. Clone o repositório

```bash
git clone https://github.com/thaiza-d/sistema-pizzaria.git
cd sistema-pizzaria
```

### 2. Crie e ative o ambiente virtual

```bash
python -m venv venv

# Windows
.\venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### 3. Instale as dependências

```bash
pip install -r requirements.txt
```

### 4. Configure as variáveis de ambiente

Crie um arquivo `.env` na raiz do projeto com base na seção [Variáveis de Ambiente](#variáveis-de-ambiente).

### 5. Rode as migrations

```bash
alembic upgrade head
```

### 6. Crie o admin inicial

```bash
python -m app.seed
```

### 7. Suba a API

```bash
uvicorn app.main:app --reload
```

A API estará disponível em: `http://localhost:8000`

Documentação interativa: `http://localhost:8000/docs`

---

## Variáveis de Ambiente

Crie um arquivo `.env` na raiz do projeto com as seguintes variáveis:

```env
# Banco de dados
DB_USER=seu_usuario_mysql
DB_PASSWORD=sua_senha_mysql
DB_HOST=localhost
DB_PORT=3306
DB_NAME=pizzaria

# JWT
SECRET_KEY=sua_chave_secreta_aqui
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Admin inicial (usado apenas no seed.py)
ADMIN_EMAIL=admin@pizzaria.com
ADMIN_SENHA=sua_senha_admin
```

> ⚠️ **Nunca suba o `.env` para o repositório.** Ele já está no `.gitignore`.

---

## Autenticação

A API usa **JWT (JSON Web Token)** com OAuth2. O fluxo é:

1. Crie uma conta em `POST /auth/criar_conta`
2. Faça login em `POST /auth/login` e receba o `access_token` e o `refresh_token`
3. Use o `access_token` no header de todas as requisições protegidas:
   ```
   Authorization: Bearer seu_token_aqui
   ```
4. Quando o `access_token` expirar, use o `refresh_token` em `GET /auth/refresh` para obter um novo

No Swagger (`/docs`), clique em **Authorize** e preencha com seu email e senha para autenticar diretamente.

---

## Endpoints

### 🔐 Auth — `/auth`

| Método | Rota | Descrição | Autenticação |
|--------|------|-----------|--------------|
| POST | `/auth/criar_conta` | Cria um novo usuário | Não |
| POST | `/auth/login` | Login com email e senha, retorna tokens | Não |
| POST | `/auth/login-form` | Login via formulário OAuth2 (Swagger) | Não |
| GET | `/auth/refresh` | Gera novo access token | Sim |
| GET | `/auth/mostrar-usuario` | Retorna dados do usuário logado | Sim |
| GET | `/auth/mostrar-todos` | Lista todos os usuários | Sim — Admin |
| PUT | `/auth/tornar_admin/{id}` | Torna um usuário admin | Sim — Admin |
| PUT | `/auth/ativar/{id}` | Ativa um usuário | Sim — Admin |
| PUT | `/auth/desativar/{id}` | Desativa um usuário | Sim — Admin |

---

### 🍕 Pedidos — `/order`

| Método | Rota | Descrição | Autenticação |
|--------|------|-----------|--------------|
| POST | `/order/criar-pedido` | Cria um pedido com itens | Sim |
| PUT | `/order/pedido/cancelar/{id}` | Cancela um pedido | Sim |
| GET | `/order/listar-usuario` | Lista pedidos do usuário logado | Sim |
| GET | `/order/listar-todos` | Lista todos os pedidos | Sim — Admin |
| DELETE | `/order/pedido/remover/{id}` | Remove um pedido | Sim |

---

## Exemplos de Uso

### Criar conta

```http
POST /auth/criar_conta
Content-Type: application/json

{
  "nome": "Maria Silva",
  "email": "maria@email.com",
  "senha": "minhasenha123"
}
```

**Resposta:**
```json
{
  "id": 1,
  "nome": "Maria Silva",
  "email": "maria@email.com",
  "ativo": true,
  "admin": false
}
```

---

### Login

```http
POST /auth/login
Content-Type: application/json

{
  "email": "maria@email.com",
  "senha": "minhasenha123"
}
```

**Resposta:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiJ9...",
  "token_type": "Bearer"
}
```

---

### Criar pedido

```http
POST /order/criar-pedido
Authorization: Bearer seu_token_aqui
Content-Type: application/json

{
  "itens": [
    {
      "quantidade": 1,
      "sabor": "Pepperoni",
      "tamanho": "grande",
      "preco_unidade": 85.00
    },
    {
      "quantidade": 2,
      "sabor": "Margherita",
      "tamanho": "media",
      "preco_unidade": 60.00
    }
  ]
}
```

**Resposta:**
```json
{
  "mensagem": "Pedido criado com sucesso! ID: 1",
  "preco_total": 205.00
}
```

---

### Listar pedidos do usuário

```http
GET /order/listar-usuario
Authorization: Bearer seu_token_aqui
```

**Resposta:**
```json
[
  {
    "id": 1,
    "status": "pendente",
    "usuario_id": 1,
    "preco": 205.00,
    "itens": [
      {
        "id": 1,
        "quantidade": 1,
        "sabor": "Pepperoni",
        "tamanho": "grande",
        "preco_unidade": 85.00,
        "pedido_id": 1
      }
    ]
  }
]
```

---

### Cancelar pedido

```http
PUT /order/pedido/cancelar/1
Authorization: Bearer seu_token_aqui
```

**Resposta:**
```json
{
  "message": "O pedido 1 foi cancelado com sucesso!"
}
```

---

## 🔒 Níveis de Acesso

| Nível | Descrição |
|-------|-----------|
| **Público** | Criar conta e fazer login |
| **Usuário autenticado** | Criar pedidos, ver seus próprios pedidos, cancelar seus pedidos |
| **Admin** | Tudo acima + listar todos os usuários e pedidos, ativar/desativar usuários, tornar outros usuários admins |

O primeiro admin é criado via `python -m app.seed`. A partir daí, admins podem promover outros usuários pela rota `PUT /auth/tornar_admin/{id}`.

---

## 📄 Licença

Este projeto foi desenvolvido para fins acadêmicos e de portfólio.