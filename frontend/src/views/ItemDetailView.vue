<script setup>
import { computed, onMounted, ref } from "vue";
import { useRouter } from "vue-router";
import api from "../services/api";
import { parseApiError } from "../utils/errors";
import { formatDate } from "../utils/format";

const props = defineProps({ id: { type: String, required: true } });
const router = useRouter();

const item = ref(null);
const loading = ref(true);
const error = ref("");
const contactError = ref("");
const contacting = ref(false);

const isLost = computed(() => item.value?.type === "LOST");

async function loadItem() {
  error.value = "";
  loading.value = true;
  try {
    const { data } = await api.get(`/items/${props.id}/`);
    item.value = data;
  } catch (e) {
    error.value = e.response?.status === 404 ? "Objeto não encontrado." : parseApiError(e).message;
  } finally {
    loading.value = false;
  }
}

// Cria o chat com quem cadastrou o objeto (ou recupera o que já existe) e abre a sala de chat.
async function startChat() {
  contactError.value = "";
  contacting.value = true;
  try {
    const { data } = await api.post("/chats/", { item: item.value.id });
    router.push({ name: "chat-room", params: { id: data.id } });
  } catch (e) {
    const { fields, message } = parseApiError(e);
    contactError.value = fields.item || message;
  } finally {
    contacting.value = false;
  }
}

onMounted(loadItem);
</script>

<template>
  <section>
    <RouterLink to="/" class="back">← Voltar para a lista</RouterLink>

    <div v-if="loading" class="loading" role="status">
      <span class="spinner" aria-hidden="true"></span>
      <span class="muted">Carregando...</span>
    </div>

    <div v-else-if="error" class="card empty">
      <p class="error">{{ error }}</p>
      <button type="button" class="btn btn-ghost btn-sm" @click="loadItem">Tentar de novo</button>
    </div>

    <article v-else class="card detail">
      <img v-if="item.photo" :src="item.photo" :alt="item.title" class="detail-photo" />

      <div class="detail-head">
        <h1>{{ item.title }}</h1>
        <span class="tags">
          <span v-if="item.status === 'RESOLVED'" class="tag tag-resolved">Resolvido</span>
          <span class="tag" :class="isLost ? 'tag-lost' : 'tag-found'">{{ isLost ? "Perdido" : "Encontrado" }}</span>
        </span>
      </div>

      <dl class="facts">
        <dt>Categoria</dt>
        <dd>{{ item.category_name }}</dd>
        <dt>{{ isLost ? "Perdido em" : "Encontrado em" }}</dt>
        <dd>{{ item.location }}</dd>
        <dt>Data</dt>
        <dd>{{ formatDate(item.date_occurred) }}</dd>
        <dt>Cadastrado por</dt>
        <dd>{{ item.is_owner ? "Você" : item.owner_name }}</dd>
      </dl>

      <p class="description">{{ item.description }}</p>

      <div v-if="item.is_owner" class="contact">
        <p class="muted">Este objeto foi cadastrado por você. As mensagens de quem entrar em contato aparecem em
          <RouterLink :to="{ name: 'my-chats' }">Conversas</RouterLink>.</p>
      </div>

      <div v-else class="contact">
        <p class="muted">
          {{ isLost ? `Encontrou este objeto? Combine a devolução com ${item.owner_name}.`
                    : `Este objeto é seu? Fale com ${item.owner_name}, que o encontrou.` }}
        </p>
        <button type="button" class="btn" :disabled="contacting" @click="startChat">
          {{ isLost ? "Falar com o Dono" : "Falar com quem achou" }}
        </button>
        <p v-if="contactError" class="error" role="alert">{{ contactError }}</p>
      </div>
    </article>
  </section>
</template>

<style scoped>


.detail-photo {
    display: block;
    width: 100%;
    max-height: 420px;
    object-fit: contain;
    background: var(--bg);
    border-radius: 8px;
    margin-bottom: 16px;
}

.detail-head {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 12px;
}

.detail-head h1 {
    margin: 0;
    overflow-wrap: anywhere;
}

.tags {
    display: flex;
    gap: 6px;
    flex-shrink: 0;
}

.facts {
    display: grid;
    grid-template-columns: max-content 1fr;
    gap: 6px 16px;
    margin: 16px 0;
    font-size: 14px;
}

.facts dt {
    color: var(--muted);
}

.facts dd {
    margin: 0;
    overflow-wrap: anywhere;
}

.description {
    white-space: pre-line;
    overflow-wrap: anywhere;
    margin: 0 0 20px;
}

.contact {
    border-top: 1px solid var(--border);
    padding-top: 16px;
    display: flex;
    flex-direction: column;
    align-items: flex-start;
    gap: 10px;
}

.contact p {
    margin: 0;
}

@media (max-width: 600px) {
    .detail-head {
        flex-direction: column;
    }

    .contact .btn {
        width: 100%;
    }
}
</style>
