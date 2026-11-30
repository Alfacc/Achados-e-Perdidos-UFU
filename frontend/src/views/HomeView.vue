<script setup>
import { onMounted, ref, watch } from "vue";
import api from "../services/api";
import { parseApiError } from "../utils/errors";
import ItemCard from "../components/ItemCard.vue";
import ItemCreateModal from "../components/ItemCreateModal.vue";
import { useNotificationsStore } from "../stores/notifications";

const items = ref([]);
const loading = ref(true);
const error = ref("");
const createType = ref(null); // null (fechado), "LOST" ou "FOUND"
const created = ref(false);

// SCRUM-14: filtro por categoria ("" = todas)
const categories = ref([]);
const selectedCategory = ref("");

// SCRUM-17: id do objeto sendo marcado como devolvido (desabilita o botão no envio)
const resolvingId = ref(null);
const actionError = ref("");

// SCRUM-18: contador do sininho no cabeçalho
const notifications = useNotificationsStore();

// O objeto recém-criado entra no topo da lista na hora, sem buscar tudo de novo
// (só se combinar com o filtro ativo).
function onCreated(item) {
  if (!selectedCategory.value || String(item.category) === String(selectedCategory.value)) {
    items.value.unshift(item);
  }
  createType.value = null;
  created.value = true;
  notifications.loadUnread(); // cadastrar pode gerar avisos (ex.: já existe um objeto parecido)
}

async function loadItems() {
  error.value = "";
  loading.value = true;
  try {
    const params = selectedCategory.value ? { category: selectedCategory.value } : {};
    const { data } = await api.get("/items/", { params });
    items.value = data;
  } catch (e) {
    error.value = parseApiError(e).message;
  } finally {
    loading.value = false;
  }
}

async function loadCategories() {
  try {
    const { data } = await api.get("/categories/");
    categories.value = data;
  } catch {
    // Sem categorias o filtro some, mas a lista continua funcionando.
  }
}

async function resolveItem(item) {
  const ok = window.confirm(`Marcar "${item.title}" como devolvido? Essa ação não pode ser desfeita.`);
  if (!ok) return;
  actionError.value = "";
  resolvingId.value = item.id;
  try {
    const { data } = await api.post(`/items/${item.id}/resolve/`);
    const index = items.value.findIndex((i) => i.id === item.id);
    if (index !== -1) items.value[index] = data;
  } catch (e) {
    actionError.value = parseApiError(e).message;
  } finally {
    resolvingId.value = null;
  }
}

watch(selectedCategory, loadItems);

onMounted(() => {
  loadItems();
  loadCategories();
});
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

    <div v-if="categories.length" class="filter">
      <label for="category-filter">Categoria</label>
      <select id="category-filter" v-model="selectedCategory">
        <option value="">Todas as categorias</option>
        <option v-for="c in categories" :key="c.id" :value="c.id">{{ c.name }}</option>
      </select>
      <button v-if="selectedCategory" type="button" class="btn btn-ghost btn-sm" @click="selectedCategory = ''">
        Limpar filtro
      </button>
    </div>

    <p v-if="actionError" class="error" role="alert">{{ actionError }}</p>

    <div v-if="loading" class="loading" role="status">
      <span class="spinner" aria-hidden="true"></span>
      <span class="muted">Carregando objetos...</span>
    </div>

    <div v-else-if="error" class="card empty">
      <p class="error">{{ error }}</p>
      <button type="button" class="btn btn-ghost btn-sm" @click="loadItems">Tentar de novo</button>
    </div>

    <div v-else-if="!items.length && selectedCategory" class="card empty">
      <p><strong>Nenhum objeto nesta categoria.</strong></p>
      <p class="muted">Tente outra categoria ou veja todos os objetos.</p>
      <button type="button" class="btn btn-sm" @click="selectedCategory = ''">Ver todas as categorias</button>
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
      <!-- SCRUM-13: o cartão inteiro abre os detalhes. SCRUM-17: o botão fica FORA do link
           (botão dentro de link não é permitido), posicionado no canto do cartão. -->
      <li v-for="item in items" :key="item.id" class="item-row">
        <RouterLink :to="{ name: 'item', params: { id: item.id } }" class="item-link">
          <ItemCard :item="item" :class="{ 'has-action': item.is_mine && item.status === 'OPEN' }" />
        </RouterLink>
        <button
          v-if="item.is_mine && item.status === 'OPEN'"
          type="button"
          class="btn btn-ghost btn-sm item-resolve"
          :disabled="resolvingId === item.id"
          @click="resolveItem(item)"
        >
          {{ resolvingId === item.id ? "Salvando..." : "Marcar como devolvido" }}
        </button>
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

.filter {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 8px;
    margin-bottom: 16px;
}

.filter label {
    font-weight: 600;
}

.filter select {
    min-width: 200px;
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

.item-row {
    position: relative;
}

/* Espaço no fim do cartão para o botão "Marcar como devolvido". */
.has-action {
    padding-bottom: 60px;
}

.item-resolve {
    position: absolute;
    left: 148px; /* alinhado ao texto do cartão: 20px de padding + 112px da foto + 16px de espaço */
    bottom: 20px;
}

@media (max-width: 600px) {
    .item-resolve {
        left: 104px; /* 20px + foto de 72px + 12px */
    }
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