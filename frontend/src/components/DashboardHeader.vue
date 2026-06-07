<template>
  <header class="sticky top-0 z-30 border-b border-slate-200 bg-white/90 backdrop-blur">
    <div class="mx-auto grid w-[min(1500px,calc(100%_-_32px))] grid-cols-[minmax(260px,1fr)_auto] items-center gap-4 py-3 max-lg:grid-cols-1">
      <form class="relative" @submit.prevent="submitSearch">
        <label class="sr-only" for="dashboard-header-search">輸入股票、題材或盤勢問題</label>
        <input
          id="dashboard-header-search"
          v-model.trim="searchText"
          class="h-12 w-full rounded-lg border border-slate-300 bg-white px-4 pr-28 text-sm font-semibold text-slate-950 outline-none transition placeholder:text-slate-400 focus:border-cyan-500 focus:ring-4 focus:ring-cyan-100"
          placeholder="輸入 2330、AI 伺服器、外資買超，或直接問 AI..."
          type="search"
        />
        <button class="absolute right-2 top-2 h-8 rounded-md bg-slate-950 px-3 text-sm font-black text-white transition hover:bg-cyan-700" type="submit">
          問 AI
        </button>
      </form>

      <div class="flex flex-wrap items-center justify-end gap-2 max-lg:justify-start">
        <button
          class="inline-flex h-10 items-center rounded-lg border border-slate-300 bg-white px-3 text-sm font-black text-slate-800 transition hover:border-slate-400 hover:bg-slate-50"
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
import { ref } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const searchText = ref('')

function submitSearch() {
  const query = searchText.value.trim()
  if (!query) return
  router.push({ name: 'chat', query: { q: query } })
  searchText.value = ''
}

function openStockSearch() {
  window.dispatchEvent(new CustomEvent('open-stock-command-palette'))
}
</script>
