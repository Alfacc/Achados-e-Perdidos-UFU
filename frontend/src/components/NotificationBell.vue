<script setup>
import { computed, watch } from "vue";
import { useRoute } from "vue-router";
import { useNotificationsStore } from "../stores/notifications";

// Sininho do cabeçalho: atualiza o contador sempre que a página muda.
const store = useNotificationsStore();
const route = useRoute();
watch(() => route.fullPath, () => store.loadUnread(), { immediate: true });

const label = computed(() =>
  store.unreadCount ? `Notificações (${store.unreadCount} não lidas)` : "Notificações"
);
</script>

<template>
  <router-link :to="{ name: 'notifications' }" class="bell" :aria-label="label" :title="label">
    <svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor"
         stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
      <path d="M18 8a6 6 0 0 0-12 0c0 7-3 9-3 9h18s-3-2-3-9" />
      <path d="M13.73 21a2 2 0 0 1-3.46 0" />
    </svg>
    <span v-if="store.unreadCount" class="bell-badge">
      {{ store.unreadCount > 99 ? "99+" : store.unreadCount }}
    </span>
  </router-link>
</template>

<style scoped>
.bell {
    position: relative;
    display: inline-grid;
    place-items: center;
    width: 38px;
    height: 38px;
    border-radius: 8px;
    color: var(--muted);
    text-decoration: none;
}

.bell:hover,
.bell.router-link-active {
    background: var(--bg);
    color: var(--text);
}

.bell-badge {
    position: absolute;
    top: 2px;
    right: 0;
    min-width: 18px;
    padding: 0 5px;
    border-radius: 9px;
    background: #d92d20;
    color: #fff;
    font-size: 11px;
    font-weight: 600;
    line-height: 18px;
    text-align: center;
}
</style>