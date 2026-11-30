<script setup>
import { onMounted, ref } from "vue";
import api from "../services/api";
import { parseApiError } from "../utils/errors";
import { formatDateTime } from "../utils/format";

const chats = ref([]);
const loading = ref(true);
const error = ref("");

async function loadChats() {
  error.value = "";
  loading.value = true;
  try {
    const { data } = await api.get("/chats/me/");
    chats.value = data;
  } catch (e) {
    error.value = parseApiError(e).message;
  } finally {
    loading.value = false;
  }
}

onMounted(loadChats);
</script>

<template>
  <section>
    <div class="page-header">
      <h1>Minhas conversas</h1>
      <p class="muted">Combine a devolução dos objetos com quem perdeu ou encontrou.</p>
    </div>

    <div v-if="loading" class="loading" role="status">
      <span class="spinner" aria-hidden="true"></span>
      <span class="muted">Carregando conversas...</span>
    </div>

    <div v-else-if="error" class="card empty">
      <p class="error">{{ error }}</p>
      <button type="button" class="btn btn-ghost btn-sm" @click="loadChats">Tentar de novo</button>
    </div>

    <div v-else-if="!chats.length" class="card empty">
      <p><strong>Nenhuma conversa ainda.</strong></p>
      <p class="muted">Abra um objeto da lista e fale com quem o cadastrou.</p>
      <RouterLink to="/" class="btn btn-sm">Ver objetos</RouterLink>
    </div>

    <ul v-else class="list">
      <li v-for="chat in chats" :key="chat.id">
        <RouterLink :to="{ name: 'chat-room', params: { id: chat.id } }" class="card chat-row">
          <img v-if="chat.item_photo" :src="chat.item_photo" :alt="chat.item_title" class="chat-photo" loading="lazy" />
          <div v-else class="chat-photo chat-photo-empty" aria-hidden="true">
            <img src="/logo.svg" alt="" />
          </div>

          <div class="chat-body">
            <div class="chat-head">
              <strong>{{ chat.other_name }}</strong>
              <time class="muted" :datetime="chat.updated_at">{{ formatDateTime(chat.updated_at) }}</time>
            </div>
            <p class="muted chat-line">
              Sobre “{{ chat.item_title }}” · {{ chat.item_type === "LOST" ? "perdido" : "encontrado" }}
            </p>
            <p class="chat-line">{{ chat.last_message }}</p>
          </div>
        </RouterLink>
      </li>
    </ul>
  </section>
</template>

<style scoped>
.page-header {
    margin-bottom: 16px;
}

.page-header h1 {
    margin: 0 0 4px;
}

.page-header p {
    margin: 0;
}



.chat-row {
    color: inherit;
    text-decoration: none;
    display: flex;
    align-items: center;
    gap: 14px;
    padding: 14px 16px;
}

.chat-photo {
    width: 56px;
    height: 56px;
    flex-shrink: 0;
    object-fit: cover;
    border-radius: 8px;
    background: var(--bg);
}

.chat-photo-empty {
    display: grid;
    place-items: center;
}

.chat-photo-empty img {
    width: 26px;
    opacity: 0.35;
}

.chat-body {
    flex: 1;
    min-width: 0;
}

.chat-head {
    display: flex;
    justify-content: space-between;
    gap: 8px;
}

.chat-head time {
    font-size: 12px;
    flex-shrink: 0;
}

.chat-line {
    margin: 2px 0 0;
    font-size: 14px;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
}
</style>
