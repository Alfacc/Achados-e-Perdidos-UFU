import { defineStore } from "pinia";
import api from "../services/api";

// SCRUM-18: contador de avisos não lidos, compartilhado entre o cabeçalho e as telas.
export const useNotificationsStore = defineStore("notifications", {
  state: () => ({ unreadCount: 0 }),
  actions: {
    async loadUnread() {
      try {
        const { data } = await api.get("/notifications/unread-count/");
        this.unreadCount = data.count;
      } catch {
        // O contador é só um atalho; falhar aqui não deve atrapalhar a página.
      }
    },
  },
});