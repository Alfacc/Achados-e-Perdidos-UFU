# Achados e Perdidos UFU

Plataforma web para a comunidade da UFU registrar objetos perdidos e encontrados nos campi.

**Stack:** Vue 3 (Vite) + Django REST Framework + SQLite, com autenticação por JWT.

**Relatório do projeto:** [Wiki do Achados e Perdidos UFU](https://github.com/Alfacc/Achados-e-Perdidos-UFU/wiki)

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
- **Cadastrar objeto encontrado**: botão "Encontrei um objeto" na página inicial. Abre o mesmo formulário (modal) do objeto perdido, com `type=FOUND`.

### Sprint 3
- **SCRUM-13**: ver uma lista de objetos cadastrados
  - SCRUM-31: componente `ItemCard` com foto, título, data, local e tag de perdido/encontrado
  - SCRUM-32: lista da página inicial (`GET /api/items/`) renderizada com `ItemCard`
  - SCRUM-33: spinner durante o carregamento e aviso "Nenhum objeto encontrado"
  - SCRUM-34: listagem ordenada por `-created_at` (mais recentes primeiro)
- **SCRUM-15**: comunicar-se com o dono de um objeto que encontrei
  - SCRUM-35: tabelas `Chat` (item, dono do item e interessado) e `Message` (chat, remetente e texto)
  - SCRUM-36: `POST /api/chats/` (cria ou recupera o chat) e `GET/POST /api/chats/<id>/messages/`
  - SCRUM-37: página de detalhes do objeto (`/objetos/:id`) com o botão "Falar com o Dono" no objeto perdido
  - SCRUM-38: sala de chat (`/chats/:id`) com balões de mensagem e busca de mensagens novas a cada 5 s
- **SCRUM-16**: comunicar-se com quem achou meu objeto
  - SCRUM-39: `GET /api/chats/me/` com os chats do usuário, dados do item e última mensagem
  - SCRUM-40: view "Minhas conversas" (`/conversas`) com foto, nome da outra pessoa e trecho da última mensagem
  - SCRUM-41: lista conectada ao endpoint; cada conversa abre a sala de chat
  - SCRUM-42: botão "Falar com quem achou" no objeto encontrado

As duas histórias de comunicação usam o mesmo chat: um por objeto e por pessoa interessada, sempre
com quem cadastrou o objeto. O e-mail dos usuários continua oculto, e as mensagens novas chegam por
consulta periódica, sem WebSocket.

### Sprint 4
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
Vazio: todas as histórias foram entregues até a Sprint 4.

## Como rodar

Pré-requisitos: Python 3.10+ e Node.js 18+.

### Back-end (terminal 1)
```bash
cd backend
python3 -m venv .venv            # Windows: python -m venv .venv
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

Depois de cada `git pull`, rode `python manage.py migrate` em `backend/` e `npm install` em `frontend/`.
Uma sprint nova pode trazer tabelas ou pacotes novos (a Sprint 3, por exemplo, criou as tabelas do chat).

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
| GET 🔒 | `/api/items/<id>/` | Detalhe de um objeto (`is_mine` indica se é do usuário logado) |
| POST 🔒 | `/api/items/<id>/resolve/` | Marca como devolvido, só o dono (SCRUM-17) |
| GET 🔒 | `/api/notifications/` | Avisos do usuário logado (SCRUM-18) |
| GET 🔒 | `/api/notifications/unread-count/` | Quantidade de avisos não lidos → `{"count": n}` |
| POST 🔒 | `/api/notifications/<id>/read/` | Marca um aviso como lido |
| POST 🔒 | `/api/notifications/read-all/` | Marca todos os avisos como lidos |
| POST 🔒 | `/api/chats/` | Cria o chat sobre um objeto (`{"item": id}`) ou devolve o que já existe |
| GET 🔒 | `/api/chats/me/` | Chats do usuário que já têm mensagem, com dados do item e a última mensagem |
| GET 🔒 | `/api/chats/<id>/` | Detalhe de um chat (só participantes) |
| GET 🔒 | `/api/chats/<id>/messages/` | Mensagens do chat, em ordem de envio |
| POST 🔒 | `/api/chats/<id>/messages/` | Envia mensagem (`{"text": "..."}`) |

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

**Chat**
- Não é possível abrir chat sobre o próprio objeto; abrir de novo o chat do mesmo objeto devolve o que já existe.
- Só os dois participantes (dono do item e interessado) veem e escrevem no chat.
- Mensagem com até 1000 caracteres, não vazia.
- Chat sem mensagem não aparece em "Minhas conversas".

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
  chat/       chats sobre um objeto (Chat) e suas mensagens (Message)
  config/     settings e rotas
frontend/src/
  views/      Login, Cadastro, Home (lista, filtro e "marcar como devolvido"), detalhes do objeto,
              Minhas conversas, sala de chat e Notificações
  components/ card de objeto, modal de cadastro (perdido ou encontrado), sininho de notificações
              e layout das telas de acesso
  router/     rotas das telas; as que exigem login redirecionam para /login
  services/   cliente Axios com renovação automática do token
  stores/     estado de autenticação e contador de notificações (Pinia)
  utils/      mensagens de erro da API e formatação de datas
```
