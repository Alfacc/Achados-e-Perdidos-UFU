<script setup>
import { nextTick, onBeforeUnmount, onMounted, ref } from "vue";
import api from "../services/api";
import { parseApiError } from "../utils/errors";
import { formatDateTime } from "../utils/format";

const MAX_MESSAGE = 1000; // mesmo limite do back-end (chat.models.Message)
const POLL_MS = 5000; // intervalo da busca de mensagens novas (setInterval)

const props = defineProps({ id: { type: String, required: true } });

const chat = ref(null);
const messages = ref([]);
const loading = ref(true);
const error = ref("");
const text = ref("");
const sending = ref(false);
const sendError = ref("");
const list = ref(null);
let timer = null;

// Troca a lista e desce até o fim quando chegou mensagem nova.
async function setMessages(data) {
  const grew = data.length > messages.value.length;
  messages.value = data;
  if (!grew) return;
  await nextTick();
  list.value.scrollTop = list.value.scrollHeight;
}

const fetchMessages = () => api.get(`/chats/${props.id}/messages/`).then(({ data }) => setMessages(data));

async function load() {
  error.value = "";
  loading.value = true;
  try {
    chat.value = (await api.get(`/chats/${props.id}/`)).data;
    loading.value = false; // mostra a sala antes de carregar as mensagens, para o scroll ter onde agir
    await fetchMessages();
    timer = setInterval(poll, POLL_MS);
  } catch (e) {
    error.value = e.response?.status === 404 ? "Chat não encontrado." : parseApiError(e).message;
  } finally {
    loading.value = false;
  }
}

// Com a aba escondida não busca nada; falha de rede passageira é ignorada até o próximo ciclo.
function poll() {
  if (!document.hidden) fetchMessages().catch(() => {});
}

async function send() {
  const body = text.value.trim();
  if (!body || sending.value) return;
  sendError.value = "";
  sending.value = true;
  try {
    await api.post(`/chats/${props.id}/messages/`, { text: body });
    text.value = "";
    await fetchMessages();
  } catch (e) {
    const { fields, message } = parseApiError(e);
    sendError.value = fields.text || message;
  } finally {
    sending.value = false;
  }
}

// Enter envia; Shift+Enter quebra a linha.
function onKeydown(event) {
  if (event.key === "Enter" && !event.shiftKey) {
    event.preventDefault();
    send();
  }
}

onMounted(load);
onBeforeUnmount(() => clearInterval(timer));
</script>

<template>
  <section class="chat">
    <RouterLink :to="{ name: 'my-chats' }" class="back">← Conversas</RouterLink>

    <div v-if="loading" class="loading" role="status">
      <span class="spinner" aria-hidden="true"></span>
      <span class="muted">Carregando...</span>
    </div>

    <div v-else-if="error" class="card empty">
      <p class="error">{{ error }}</p>
      <button type="button" class="btn btn-ghost btn-sm" @click="load">Tentar de novo</button>
    </div>

    <div v-else class="card chat-card">
      <header class="chat-head">
        <div>
          <strong>{{ chat.other_name }}</strong>
          <p class="muted">
            Sobre
            <RouterLink :to="{ name: 'item', params: { id: chat.item } }">{{ chat.item_title }}</RouterLink>
          </p>
        </div>
        <span class="tag" :class="chat.item_type === 'LOST' ? 'tag-lost' : 'tag-found'">
          {{ chat.item_type === "LOST" ? "Perdido" : "Encontrado" }}
        </span>
      </header>

      <ol ref="list" class="messages" aria-live="polite">
        <li v-for="m in messages" :key="m.id" class="bubble" :class="{ mine: m.is_mine }">
          <p>{{ m.text }}</p>
          <time :datetime="m.created_at">{{ formatDateTime(m.created_at) }}</time>
        </li>
      </ol>

      <form class="composer" @submit.prevent="send">
        <textarea
          v-model="text"
          aria-label="Mensagem"
          rows="2"
          :maxlength="MAX_MESSAGE"
          placeholder="Escreva uma mensagem... (Enter envia, Shift+Enter quebra a linha)"
          :aria-invalid="!!sendError"
          @keydown="onKeydown"
        ></textarea>
        <button type="submit" class="btn" :disabled="sending || !text.trim()">Enviar</button>
      </form>
      <p v-if="sendError" class="error send-error" role="alert">{{ sendError }}</p>
    </div>
  </section>
</template>

<style scoped>


.chat-card {
    display: flex;
    flex-direction: column;
    padding: 0;
    height: calc(100vh - 170px);
    min-height: 420px;
}

.chat-head {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 12px;
    padding: 14px 20px;
    border-bottom: 1px solid var(--border);
}

.chat-head p {
    margin: 2px 0 0;
    font-size: 14px;
    overflow-wrap: anywhere;
}

.messages {
    flex: 1;
    overflow-y: auto;
    list-style: none;
    margin: 0;
    padding: 16px 20px;
    display: flex;
    flex-direction: column;
    gap: 8px;
    background: var(--bg);
}


.bubble {
    max-width: 75%;
    align-self: flex-start;
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 12px 12px 12px 4px;
    padding: 8px 12px;
}

.bubble.mine {
    align-self: flex-end;
    background: var(--primary-soft);
    border-color: transparent;
    border-radius: 12px 12px 4px 12px;
}

.bubble p {
    margin: 0;
    white-space: pre-line;
    overflow-wrap: anywhere;
}

.bubble time {
    display: block;
    margin-top: 2px;
    font-size: 11px;
    color: var(--muted);
    text-align: right;
}

.composer {
    flex-direction: row;
    align-items: flex-end;
    gap: 8px;
    padding: 12px 20px;
    border-top: 1px solid var(--border);
}

.composer textarea {
    flex: 1;
    resize: none;
}

.send-error {
    padding: 0 20px 12px;
}


@media (max-width: 600px) {
    .chat-head,
    .messages,
    .composer {
        padding-left: 12px;
        padding-right: 12px;
    }

    .bubble {
        max-width: 88%;
    }
}
</style>
