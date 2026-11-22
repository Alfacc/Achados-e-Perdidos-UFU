<script setup>
import { onMounted, ref } from "vue";
import api from "../services/api";
import { parseApiError } from "../utils/errors";
import ItemCard from "../components/ItemCard.vue";
import ItemCreateModal from "../components/ItemCreateModal.vue";

const items = ref([]);
const loading = ref(true);
const error = ref("");
const createType = ref(null); // null (fechado), "LOST" ou "FOUND"
const created = ref(false);

// O objeto recém-criado entra no topo da lista na hora, sem buscar tudo de novo.
function onCreated(item) {
  items.value.unshift(item);
  createType.value = null;
  created.value = true;
}

async function loadItems() {
  error.value = "";
  loading.value = true;
  try {
    const { data } = await api.get("/items/");
    items.value = data;
  } catch (e) {
    error.value = parseApiError(e).message;
  } finally {
    loading.value = false;
  }
}

onMounted(loadItems);
</script>

<template>
  <section>
    <div class="page-header">
      <div>
        <h1>Objetos cadastrados</h1>
        <p class="muted">Itens perdidos e encontrados no campus.</p>
      </div>
      <div class="header-actions">
        <button type="button" class="btn" @click="createType = 'LOST'">+ Perdi um objeto</button>
        <button type="button" class="btn" @click="createType = 'FOUND'">+ Encontrei um objeto</button>
      </div>
    </div>

    <p v-if="created" class="notice" role="status">
      Objeto cadastrado com sucesso!
      <button type="button" class="notice-close" aria-label="Fechar aviso" @click="created = false">×</button>
    </p>

    <div v-if="loading" class="loading" role="status">
      <span class="spinner" aria-hidden="true"></span>
      <span class="muted">Carregando objetos...</span>
    </div>

    <div v-else-if="error" class="card empty">
      <p class="error">{{ error }}</p>
      <button type="button" class="btn btn-ghost btn-sm" @click="loadItems">Tentar de novo</button>
    </div>

    <div v-else-if="!items.length" class="card empty">
      <p><strong>Nenhum objeto encontrado.</strong></p>
      <p class="muted">Perdeu ou achou alguma coisa? Cadastre e ajude o objeto a voltar para o dono.</p>
      <div class="empty-actions">
        <button type="button" class="btn btn-sm" @click="createType = 'LOST'">Cadastrar objeto perdido</button>
        <button type="button" class="btn btn-sm" @click="createType = 'FOUND'">Cadastrar objeto encontrado</button>
      </div>
    </div>

    <ul v-else class="list">
      <li v-for="item in items" :key="item.id">
        <RouterLink :to="{ name: 'item', params: { id: item.id } }" class="item-link">
          <ItemCard :item="item" />
        </RouterLink>
      </li>
    </ul>

    <ItemCreateModal
      v-if="createType"
      :key="createType"
      :type="createType"
      @created="onCreated"
      @close="createType = null"
    />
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

.header-actions,
.empty-actions {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
}

.empty-actions {
    justify-content: center;
}

.notice-close {
    background: none;
    border: 0;
    font-size: 20px;
    line-height: 1;
    color: inherit;
    cursor: pointer;
}




.item-link {
    display: block;
    color: inherit;
    text-decoration: none;
    border-radius: 12px;
}

.item-link:focus-visible {
    outline: 2px solid var(--primary);
    outline-offset: 2px;
}

@media (max-width: 600px) {
    .page-header {
        flex-direction: column;
        align-items: stretch;
    }

    .header-actions .btn {
        flex: 1;
    }
}
</style>
