<script setup>
import { formatDate } from "../utils/format";

// Card de um objeto na lista: foto, título, tags (perdido/encontrado e resolvido), categoria, local e data.
defineProps({ item: { type: Object, required: true } });
</script>

<template>
  <article class="card item">
    <img v-if="item.photo" :src="item.photo" :alt="item.title" class="item-photo" loading="lazy" />
    <div v-else class="item-photo item-photo-empty" aria-hidden="true">
      <img src="/logo.svg" alt="" />
    </div>

    <div class="item-body">
      <div class="item-head">
        <strong class="item-title">{{ item.title }}</strong>
        <span class="tags">
          <span v-if="item.status === 'RESOLVED'" class="tag tag-resolved">Resolvido</span>
          <span class="tag" :class="item.type === 'LOST' ? 'tag-lost' : 'tag-found'">
            {{ item.type === "LOST" ? "Perdido" : "Encontrado" }}
          </span>
        </span>
      </div>
      <p class="item-meta muted">
        {{ item.category_name }} · {{ item.location }} · {{ formatDate(item.date_occurred) }}
      </p>
      <p class="item-description">{{ item.description }}</p>
      <p class="item-owner muted">Cadastrado por {{ item.is_owner ? "você" : item.owner_name }}</p>
    </div>
  </article>
</template>

<style scoped>
.item {
    display: grid;
    grid-template-columns: 112px 1fr;
    gap: 16px;
    align-items: start;
    height: 100%;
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

@media (max-width: 600px) {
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
