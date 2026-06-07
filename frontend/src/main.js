import { createApp } from 'vue'
import { createRouter, createWebHistory } from 'vue-router'
import App from './App.vue'
import HomeView from './views/HomeView.vue'
import ChatView from './views/ChatView.vue'
import SectorTopicView from './views/SectorTopicView.vue'
import WatchlistView from './views/WatchlistView.vue'
import NewsInsightsView from './views/NewsInsightsView.vue'
import SettingsView from './views/SettingsView.vue'
import './styles.css'

const routes = [
  { path: '/', name: 'home', component: HomeView },
  { path: '/chat', name: 'chat', component: ChatView },
  { path: '/sectors/:sectorName?', name: 'sector-topic', component: SectorTopicView, props: true },
  { path: '/watchlist', name: 'watchlist', component: WatchlistView },
  { path: '/news', name: 'news-insights', component: NewsInsightsView },
  { path: '/settings', name: 'settings', component: SettingsView },
  { path: '/stocks/:symbol', name: 'stock-detail', component: () => import('./views/StockDetailView.vue'), props: true },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

createApp(App).use(router).mount('#app')
