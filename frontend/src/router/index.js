import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '../views/HomeView.vue'
import PayloadConsole from '../views/PayloadConsole.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    { path: '/', name: 'payload', component: PayloadConsole },
    { path: '/welcome', name: 'home', component: HomeView },
  ],
})

export default router
