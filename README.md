# Achados e Perdidos UFU

Plataforma web para a comunidade da UFU registrar objetos perdidos e encontrados nos campi.

**Stack:** Vue 3 (Vite) + Django REST Framework + SQLite, com autenticação por JWT.

## Sprints

### Sprint 1: ajustes iniciais
Repositório, escolha das tecnologias, definição do sistema e backlog.

### Sprint 2
- **SCRUM-10**: cadastro e login com e-mail UFU
- **SCRUM-12**: cadastrar objeto perdido
  - SCRUM-23: modelar e criar a tabela de Item no SQLite
  - SCRUM-24: serializer e endpoint (POST) do objeto perdido
  - SCRUM-25: interface do formulário "Perdi um objeto"
  - SCRUM-26: conexão do formulário com a API via Axios e tratamento de erros
- **Cadastrar objeto encontrado**: botão "Encontrei um objeto" na página inicial, usando o mesmo formulário (modal) do objeto perdido com `type=FOUND`

### Sprint 3
- **SCRUM-13**: lista de objetos cadastrados na página inicial (mais recentes primeiro), com foto, categoria, local, data e quem cadastrou

### Sprint 4 (25/11 a 29/11)
- **SCRUM-14**: filtrar objetos por categoria
  - Seletor "Categoria" na página inicial; a API aceita `GET /api/items/?category=<id>`.
  - Mensagem própria quando a categoria escolhida não tem objetos, com atalho para ver todas.
- **SCRUM-17**: marcar um objeto perdido/encontrado como devolvido
  - Botão "Marcar como devolvido", visível só para quem cadastrou o objeto e enquanto ele estiver em aberto.
  - Pede confirmação, muda o `status` para `RESOLVED`, grava `resolved_at` e mostra o selo "Devolvido".
- **SCRUM-18**: ser notificado se um objeto parecido com o que perdi for encontrado
  - Ao cadastrar um objeto, o sistema procura objetos parecidos (veja as regras abaixo) e cria um aviso para quem perdeu.
  - Sininho no cabeçalho com a quantidade de avisos não lidos e tela **Notificações** (`/notificacoes`) com os dados do objeto encontrado.

### Backlog
| Ticket | História |
|---|---|
| SCRUM-15 | Comunicar-se com o dono de um objeto que encontrei |
| SCRUM-16 | Comunicar-se com quem achou meu objeto |

## Como rodar

Pré-requisitos: Python 3.10+ e Node.js 18+.

### Back-end (terminal 1)
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser # opcional, para usar /admin
python manage.py runserver       # API em http://localhost:8000/api/
```

### Front-end (terminal 2)
```bash
cd frontend
cp .env.example .env             # opcional: o padrão já aponta para localhost:8000
npm install
npm run dev                      # http://localhost:5173
```

Acesse o sistema em **http://localhost:5173**. A porta 8000 serve só a API (`/api/`) e o
painel administrativo (`/admin/`), por isso `http://localhost:8000/` retorna 404.

> **Atenção:** cada comando precisa rodar na pasta certa. O `manage.py` fica em `backend/`
> e o `package.json` em `frontend/`. Rodar na raiz do repositório dá erro de arquivo não encontrado.

### Testes do back-end
```bash
cd backend
python manage.py test
```

## Endpoints

Rotas marcadas com 🔒 exigem o cabeçalho `Authorization: Bearer <access token>`.

| Método | Rota | Descrição |
|---|---|---|
| POST | `/api/auth/register/` | Cadastro (apenas e-mail UFU) |
| POST | `/api/auth/login/` | Login → `access`, `refresh`, `user` |
| POST | `/api/auth/token/refresh/` | Renova o access token |
| GET 🔒 | `/api/auth/me/` | Usuário logado |
| GET 🔒 | `/api/categories/` | Lista de categorias |
| GET 🔒 | `/api/items/` | Lista de objetos (mais recentes primeiro) |
| GET 🔒 | `/api/items/?category=<id>` | Lista filtrada por categoria (SCRUM-14) |
| POST 🔒 | `/api/items/` | Cadastra objeto (`multipart/form-data` quando houver foto) |
| GET 🔒 | `/api/items/<id>/` | Detalhe de um objeto |
| POST 🔒 | `/api/items/<id>/resolve/` | Marca como devolvido, só o dono (SCRUM-17) |
| GET 🔒 | `/api/notifications/` | Avisos do usuário logado (SCRUM-18) |
| GET 🔒 | `/api/notifications/unread-count/` | Quantidade de avisos não lidos → `{"count": n}` |
| POST 🔒 | `/api/notifications/<id>/read/` | Marca um aviso como lido |
| POST 🔒 | `/api/notifications/read-all/` | Marca todos os avisos como lidos |

## Regras de validação

**Conta**
- E-mail dos domínios em `ALLOWED_EMAIL_DOMAINS` (hoje `ufu.br`, incluindo subdomínios como `discente.ufu.br`), sem diferenciar maiúsculas.
- Senha com pelo menos 8 caracteres, uma letra maiúscula, uma minúscula e um número.

**Objeto**
- Título com até 120 caracteres, local com até 150 e descrição com até 1000.
- A data em que o objeto foi perdido/encontrado não pode estar no futuro.
- Foto opcional, apenas imagem, com até `MAX_PHOTO_MB` (5 MB).
- `owner` e `status` são definidos pelo servidor (usuário logado e `OPEN`) e não podem ser enviados pelo cliente.
- Filtro por categoria: o valor de `category` precisa ser um número (senão, 400). Uma categoria sem objetos retorna lista vazia.

**Marcar como devolvido**
- Só quem cadastrou o objeto pode marcá-lo (outros usuários recebem 403).
- Um objeto já devolvido não pode ser marcado de novo (400). A ação não pode ser desfeita.

**Notificações (objetos parecidos)**

Um aviso é criado para o dono do objeto **perdido** quando ele e um objeto **encontrado**:
- estão em aberto (`OPEN`);
- são da mesma categoria e de usuários diferentes;
- têm data de encontro igual ou posterior à data da perda;
- têm textos parecidos: pelo menos 1 palavra em comum nos títulos, ou pelo menos 2 palavras em comum somando título e descrição. A comparação ignora acentos, maiúsculas, plural simples e palavras comuns ("de", "com", "para"...).

A verificação roda nos dois sentidos: ao cadastrar um encontrado (avisa quem perdeu) e ao cadastrar um perdido (se já existir um encontrado parecido).
Cada par perdido/encontrado gera no máximo um aviso, e cada usuário só vê os próprios avisos.

## Configurações

**Back-end** (`backend/config/settings.py`)
- `ALLOWED_EMAIL_DOMAINS`: domínios aceitos no cadastro. Para testar sem e-mail UFU em desenvolvimento, adicione temporariamente `"gmail.com"`.
- `MAX_PHOTO_MB`: tamanho máximo da foto.
- Variáveis de ambiente: `DJANGO_SECRET_KEY` (obrigatória em produção), `DJANGO_DEBUG` (`1`/`0`) e `DJANGO_ALLOWED_HOSTS` (separados por vírgula).

**Front-end** (`frontend/.env`)
- `VITE_API_URL`: endereço da API (padrão `http://localhost:8000/api`).

## Estrutura

```
backend/
  accounts/   usuário com login por e-mail, cadastro, login JWT
  items/      categorias, objetos (Item) e avisos (Notification), com as categorias iniciais criadas via migration
              matching.py: regra de "objeto parecido" que gera os avisos
  config/     settings e rotas
frontend/src/
  views/      Login, Cadastro, Home (lista, filtro e "marcar como devolvido") e Notificações
  components/ modal de cadastro de objeto, sininho de notificações e layout das telas de acesso
  services/   cliente Axios com renovação automática do token
  stores/     estado de autenticação e contador de notificações (Pinia)
```