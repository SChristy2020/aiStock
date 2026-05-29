import { createApp } from 'vue'
import { createRouter, createWebHistory } from 'vue-router'
import App from './App.vue'
import HomeView from './views/HomeView.vue'
import ChatView from './views/ChatView.vue'
import SectorTopicView from './views/SectorTopicView.vue'
import './styles.css'

const routes = [
  { path: '/', name: 'home', component: HomeView },
  { path: '/chat', name: 'chat', component: ChatView },
  { path: '/sectors/:sectorName?', name: 'sector-topic', component: SectorTopicView, props: true },
  { path: '/stocks/:symbol', name: 'stock-detail', component: () => import('./views/StockDetailView.vue'), props: true },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

createApp(App).use(router).mount('#app')
