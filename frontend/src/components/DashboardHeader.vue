<template>
  <header class="dashboard-header sticky top-0 z-30 border-b backdrop-blur" :class="headerThemeClass">
    <div class="mx-auto grid w-[min(1500px,calc(100%_-_32px))] grid-cols-[minmax(260px,1fr)_auto] items-center gap-4 py-3 max-lg:grid-cols-1">
      <form class="relative" @submit.prevent="submitSearch">
        <label class="sr-only" for="dashboard-header-search">輸入股票、題材或盤勢問題</label>
        <input
          id="dashboard-header-search"
          v-model.trim="searchText"
          class="dashboard-header__input h-12 w-full rounded-lg border px-4 pr-28 text-sm font-semibold outline-none transition focus:border-cyan-500 focus:ring-4 focus:ring-cyan-100"
          placeholder="輸入 2330、AI 伺服器、外資買超，或直接問 AI..."
          type="search"
        />
        <button class="dashboard-header__primary absolute right-2 top-2 h-8 rounded-md px-3 text-sm font-black transition" type="submit">
          問 AI
        </button>
      </form>

      <div class="flex flex-wrap items-center justify-end gap-2 max-lg:justify-start">
        <button
          class="dashboard-header__secondary inline-flex h-10 items-center rounded-lg border px-3 text-sm font-black transition"
          type="button"
          @click="openStockSearch"
        >
          股票搜尋
        </button>
      </div>
    </div>
  </header>
</template>

<script setup>
import { computed, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useTheme } from '../composables/useTheme'
import { useAIContextStore } from '../features/ai-chat/composables/useAIContextStore'

const router = useRouter()
const aiContextStore = useAIContextStore()
const searchText = ref('')
const { isDark } = useTheme()
const headerThemeClass = computed(() => (isDark.value ? 'border-slate-700/60 bg-slate-950/90' : 'border-slate-200 bg-white/90'))

function submitSearch() {
  const query = searchText.value.trim()
  if (!query) return
  aiContextStore.openAIChatWithContext(router, {
    question: query,
    pageType: 'dashboard',
    entityType: 'market',
    entityId: 'tw-market',
    sourceView: 'DashboardHeader',
  })
  searchText.value = ''
}

function openStockSearch() {
  window.dispatchEvent(new CustomEvent('open-stock-command-palette'))
}
</script>

<style scoped>
.dashboard-header__input,
.dashboard-header__primary,
.dashboard-header__secondary {
  transition: background-color 180ms ease, border-color 180ms ease, color 180ms ease, box-shadow 180ms ease;
}

:global([data-theme="dark"] .dashboard-header__input) {
  border-color: rgba(148, 163, 184, 0.24);
  background: #15202c;
  color: #f8fafc;
}

:global([data-theme="dark"] .dashboard-header__input::placeholder) {
  color: #94a3b8;
}

:global([data-theme="dark"] .dashboard-header__primary) {
  background: #e2e8f0;
  color: #020617;
}

:global([data-theme="dark"] .dashboard-header__primary:hover) {
  background: #67e8f9;
  color: #082f49;
}

:global([data-theme="dark"] .dashboard-header__secondary) {
  border-color: rgba(148, 163, 184, 0.24);
  background: #172231;
  color: #e2e8f0;
}

:global([data-theme="dark"] .dashboard-header__secondary:hover) {
  border-color: rgba(103, 232, 249, 0.28);
  background: #1d2b3b;
}

:global([data-theme="light"] .dashboard-header__input) {
  border-color: #cbd5e1;
  background: #ffffff;
  color: #0f172a;
}

:global([data-theme="light"] .dashboard-header__input::placeholder) {
  color: #94a3b8;
}

:global([data-theme="light"] .dashboard-header__primary) {
  background: #020617;
  color: #f8fafc;
}

:global([data-theme="light"] .dashboard-header__primary:hover) {
  background: #0e7490;
}

:global([data-theme="light"] .dashboard-header__secondary) {
  border-color: #cbd5e1;
  background: #ffffff;
  color: #1e293b;
}

:global([data-theme="light"] .dashboard-header__secondary:hover) {
  border-color: #94a3b8;
  background: #f8fafc;
}
</style>
