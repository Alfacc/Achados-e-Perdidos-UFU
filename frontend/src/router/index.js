import { createRouter, createWebHistory } from "vue-router";
import { useAuthStore } from "../stores/auth";
import ChatRoom from "../views/ChatRoom.vue";
import HomeView from "../views/HomeView.vue";
import ItemDetailView from "../views/ItemDetailView.vue";
import MyChatsView from "../views/MyChatsView.vue";
import LoginView from "../views/LoginView.vue";
import NotificationsView from "../views/NotificationsView.vue";
import RegisterView from "../views/RegisterView.vue";

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: "/", name: "home", component: HomeView, meta: { requiresAuth: true } },
    { path: "/objetos/:id(\\d+)", name: "item", component: ItemDetailView, props: true, meta: { requiresAuth: true } },
    { path: "/conversas", name: "my-chats", component: MyChatsView, meta: { requiresAuth: true } },
    { path: "/chats/:id(\\d+)", name: "chat-room", component: ChatRoom, props: true, meta: { requiresAuth: true } },
    { path: "/notificacoes", name: "notifications", component: NotificationsView, meta: { requiresAuth: true } },
    { path: "/login", name: "login", component: LoginView, meta: { guestOnly: true } },
    { path: "/cadastro", name: "register", component: RegisterView, meta: { guestOnly: true } },
    { path: "/:pathMatch(.*)*", redirect: { name: "home" } },
  ],
});

router.beforeEach((to) => {
  const auth = useAuthStore();
  if (to.meta.requiresAuth && !auth.isAuthenticated) {
    return { name: "login", query: { redirect: to.fullPath } };
  }
  if (to.meta.guestOnly && auth.isAuthenticated) return { name: "home" };
});

export default router;