<script setup>
import { computed, onMounted, ref } from "vue";
import api from "../services/api";
import { parseApiError } from "../utils/errors";
import { useNotificationsStore } from "../stores/notifications";

// SCRUM-18: avisos de objetos encontrados parecidos com os que o usuário perdeu.
const notifications = ref([]);
const loading = ref(true);
const error = ref("");
const actionError = ref("");
const markingAll = ref(false);
const store = useNotificationsStore(); // contador do sininho no cabeçalho

const unread = computed(() => notifications.value.filter((n) => !n.is_read).length);

// "2026-11-03" -> "03/11/2026"
function formatDate(iso) {
  return iso ? iso.split("-").reverse().join("/") : "";
}

// "2026-11-30T16:20:00Z" -> data e hora no fuso do navegador
function formatDateTime(iso) {
  return iso ? new Date(iso).toLocaleString("pt-BR", { dateStyle: "short", timeStyle: "short" }) : "";
}

async function load() {
  error.value = "";
  loading.value = true;
  try {
    const { data } = await api.get("/notifications/");
    notifications.value = data;
  } catch (e) {
    error.value = parseApiError(e).message;
  } finally {
    loading.value = false;
  }
}

async function markRead(notification) {
  actionError.value = "";
  try {
    const { data } = await api.post(`/notifications/${notification.id}/read/`);
    Object.assign(notification, data);
    store.loadUnread();
  } catch (e) {
    actionError.value = parseApiError(e).message;
  }
}

async function markAllRead() {
  actionError.value = "";
  markingAll.value = true;
  try {
    await api.post("/notifications/read-all/");
    notifications.value.forEach((n) => (n.is_read = true));
    store.loadUnread();
  } catch (e) {
    actionError.value = parseApiError(e).message;
  } finally {
    markingAll.value = false;
  }
}

onMounted(load);
</script>

<template>
  <section>
    <div class="page-header">
      <div>
        <h1>Notificações</h1>
        <p class="muted">Avisamos quando alguém encontra um objeto parecido com o que você perdeu.</p>
      </div>
      <div class="header-actions">
        <router-link :to="{ name: 'home' }" class="btn btn-ghost">Voltar</router-link>
        <button v-if="unread" type="button" class="btn" :disabled="markingAll" @click="markAllRead">
          {{ markingAll ? "Salvando..." : "Marcar todas como lidas" }}
        </button>
      </div>
    </div>

    <p v-if="actionError" class="error" role="alert">{{ actionError }}</p>

    <p v-if="loading" class="muted">Carregando...</p>

    <div v-else-if="error" class="card empty">
      <p class="error">{{ error }}</p>
      <button type="button" class="btn btn-ghost btn-sm" @click="load">Tentar de novo</button>
    </div>

    <div v-else-if="!notifications.length" class="card empty">
      <p><strong>Nenhuma notificação por enquanto.</strong></p>
      <p class="muted">Quando alguém cadastrar um objeto encontrado parecido com o que você perdeu, ele aparece aqui.</p>
    </div>

    <ul v-else class="list">
      <li
        v-for="n in notifications"
        :key="n.id"
        class="card notification"
        :class="{ 'notification-unread': !n.is_read }"
      >
        <p class="notification-head">
          <span v-if="!n.is_read" class="dot" aria-label="Não lida"></span>
          Encontraram um objeto parecido com <strong>"{{ n.lost_item_title }}"</strong>
          <span class="muted notification-date">· {{ formatDateTime(n.created_at) }}</span>
        </p>

        <div class="item">
          <img v-if="n.found_item.photo" :src="n.found_item.photo" :alt="n.found_item.title" class="item-photo" loading="lazy" />
          <div v-else class="item-photo item-photo-empty" aria-hidden="true">
            <img src="/logo.svg" alt="" />
          </div>

          <div class="item-body">
            <div class="item-head">
              <strong class="item-title">{{ n.found_item.title }}</strong>
              <span class="tags">
                <span v-if="n.found_item.status === 'RESOLVED'" class="tag tag-resolved">Devolvido</span>
                <span class="tag tag-found">Encontrado</span>
              </span>
            </div>
            <p class="item-meta muted">
              {{ n.found_item.category_name }} · {{ n.found_item.location }} · {{ formatDate(n.found_item.date_occurred) }}
            </p>
            <p class="item-description">{{ n.found_item.description }}</p>
            <p class="item-owner muted">Encontrado por {{ n.found_item.owner_name }}</p>
            <button v-if="!n.is_read" type="button" class="btn btn-ghost btn-sm item-action" @click="markRead(n)">
              Marcar como lida
            </button>
          </div>
        </div>
      </li>
    </ul>
  </section>
</template>

<style scoped>
.page-header {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 16px;
    margin-bottom: 16px;
}

.page-header h1 {
    margin: 0 0 4px;
}

.page-header p {
    margin: 0;
}

.header-actions {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
}

.empty {
    text-align: center;
    padding: 32px 20px;
}

.empty p {
    margin: 0 0 8px;
}

.notification-unread {
    border-left: 4px solid #d92d20;
}

.notification-head {
    margin: 0 0 12px;
}

.notification-date {
    font-size: 13px;
}

.dot {
    display: inline-block;
    width: 8px;
    height: 8px;
    margin-right: 6px;
    border-radius: 50%;
    background: #d92d20;
    vertical-align: middle;
}

.item {
    display: grid;
    grid-template-columns: 112px 1fr;
    gap: 16px;
    align-items: start;
}

.item-photo {
    width: 112px;
    height: 112px;
    object-fit: cover;
    border-radius: 8px;
    background: var(--bg);
}

.item-photo-empty {
    display: grid;
    place-items: center;
}

.item-photo-empty img {
    width: 44px;
    opacity: 0.35;
}

.item-body {
    min-width: 0;
}

.item-head {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 8px;
}

.item-title {
    font-size: 17px;
    overflow-wrap: anywhere;
}

.tags {
    display: flex;
    gap: 6px;
    flex-shrink: 0;
}

.tag-resolved {
    background: #e7f6ec;
    color: #067647;
}

.item-meta {
    margin: 4px 0 8px;
    font-size: 14px;
}

.item-description {
    margin: 0 0 8px;
    overflow-wrap: anywhere;
    white-space: pre-line;
}

.item-owner {
    margin: 0;
    font-size: 13px;
}

.item-action {
    margin-top: 10px;
}

@media (max-width: 600px) {
    .page-header {
        flex-direction: column;
        align-items: stretch;
    }

    .item {
        grid-template-columns: 72px 1fr;
        gap: 12px;
    }

    .item-photo {
        width: 72px;
        height: 72px;
    }

    .item-head {
        flex-direction: column;
    }
}
</style>