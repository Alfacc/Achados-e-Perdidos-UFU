<script setup>
import { onMounted, ref, watch } from "vue";
import api from "../services/api";
import { parseApiError } from "../utils/errors";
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

// "2026-11-03" -> "03/11/2026" (sem passar por Date, para não sofrer com fuso horário).
function formatDate(iso) {
  return iso ? iso.split("-").reverse().join("/") : "";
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

    <p v-if="loading" class="muted">Carregando...</p>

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
      <p><strong>Nenhum objeto cadastrado ainda.</strong></p>
      <p class="muted">Perdeu ou achou alguma coisa? Cadastre e ajude o objeto a voltar para o dono.</p>
      <div class="empty-actions">
        <button type="button" class="btn btn-sm" @click="createType = 'LOST'">Cadastrar objeto perdido</button>
        <button type="button" class="btn btn-sm" @click="createType = 'FOUND'">Cadastrar objeto encontrado</button>
      </div>
    </div>

    <ul v-else class="list">
      <li v-for="item in items" :key="item.id" class="card item">
        <img v-if="item.photo" :src="item.photo" :alt="item.title" class="item-photo" loading="lazy" />
        <div v-else class="item-photo item-photo-empty" aria-hidden="true">
          <img src="/logo.svg" alt="" />
        </div>

        <div class="item-body">
          <div class="item-head">
            <strong class="item-title">{{ item.title }}</strong>
            <span class="tags">
              <span v-if="item.status === 'RESOLVED'" class="tag tag-resolved">Devolvido</span>
              <span class="tag" :class="item.type === 'LOST' ? 'tag-lost' : 'tag-found'">
                {{ item.type === "LOST" ? "Perdido" : "Encontrado" }}
              </span>
            </span>
          </div>
          <p class="item-meta muted">
            {{ item.category_name }} · {{ item.location }} · {{ formatDate(item.date_occurred) }}
          </p>
          <p class="item-description">{{ item.description }}</p>
          <p class="item-owner muted">Cadastrado por {{ item.owner_name }}</p>
          <button
            v-if="item.is_mine && item.status === 'OPEN'"
            type="button"
            class="btn btn-ghost btn-sm item-resolve"
            :disabled="resolvingId === item.id"
            @click="resolveItem(item)"
          >
            {{ resolvingId === item.id ? "Salvando..." : "Marcar como devolvido" }}
          </button>
        </div>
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

.tag-resolved {
    background: #e7f6ec;
    color: #067647;
}

.notice-close {
    background: none;
    border: 0;
    font-size: 20px;
    line-height: 1;
    color: inherit;
    cursor: pointer;
}

.empty {
    text-align: center;
    padding: 32px 20px;
}

.empty p {
    margin: 0 0 8px;
}

.empty .btn {
    margin-top: 8px;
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

.item-meta {
    margin: 4px 0 8px;
    font-size: 14px;
}

.item-description {
    margin: 0 0 8px;
    display: -webkit-box;
    -webkit-line-clamp: 3;
    line-clamp: 3;
    -webkit-box-orient: vertical;
    overflow: hidden;
    overflow-wrap: anywhere;
    white-space: pre-line;
}

.item-owner {
    margin: 0;
    font-size: 13px;
}

.item-resolve {
    margin-top: 10px;
}

@media (max-width: 600px) {
    .page-header {
        flex-direction: column;
        align-items: stretch;
    }

    .header-actions .btn {
        flex: 1;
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