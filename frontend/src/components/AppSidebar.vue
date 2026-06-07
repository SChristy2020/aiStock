<template>
  <aside :class="asideClass">
    <div class="flex h-full min-h-0 flex-col p-5 max-xl:h-auto">
      <RouterLink class="inline-flex items-center gap-3 text-white no-underline" to="/">
        <span class="grid size-10 place-items-center rounded-lg border border-cyan-300/30 bg-cyan-300/12 text-sm font-black text-cyan-200">AI</span>
        <span>
          <strong class="block text-lg font-black">AI 台股助手</strong>
          <span class="text-xs font-bold uppercase tracking-[.16em] text-slate-500">Market OS</span>
        </span>
      </RouterLink>

      <div class="mt-6 rounded-lg border border-white/10 bg-white/6 p-4">
        <p class="m-0 text-[11px] font-black uppercase tracking-[.18em] text-cyan-200/80">全域工具</p>
        <button
          class="mt-3 flex min-h-11 w-full items-center justify-between rounded-lg border border-cyan-300/25 bg-cyan-300/10 px-3 py-2 text-left text-sm font-bold text-cyan-50 transition hover:bg-cyan-300/20"
          type="button"
          @click="openCommandPalette"
        >
          <span>股票搜尋 / Command Palette</span>
          <span class="rounded-md border border-cyan-300/25 bg-cyan-300/10 px-1.5 py-0.5 text-[10px] font-black text-cyan-100">Ctrl K</span>
        </button>
      </div>

      <nav class="mt-7 grid flex-1 content-start gap-5 overflow-y-auto pr-1 [scrollbar-width:thin] max-xl:grid-cols-2 max-xl:overflow-visible max-xl:pr-0 max-md:grid-cols-1" aria-label="網站導覽">
        <section v-for="section in sections" :key="section.title" class="grid gap-2">
          <p class="m-0 text-[11px] font-black uppercase tracking-[.18em] text-cyan-200/80">{{ section.title }}</p>
          <div class="grid gap-1">
            <button
              v-for="item in section.items"
              :key="item.label"
              class="flex min-h-10 w-full items-center justify-between gap-3 rounded-lg border px-3 py-2 text-left text-sm font-bold transition"
              :class="isActive(item) ? 'border-cyan-300/25 bg-cyan-300/10 text-white' : 'border-transparent text-slate-300 hover:border-cyan-300/25 hover:bg-white/6 hover:text-white'"
              type="button"
              @click="handleItem(item)"
            >
              <span>{{ item.label }}</span>
              <span v-if="item.badge" class="rounded-md border border-cyan-300/25 bg-cyan-300/10 px-1.5 py-0.5 text-[10px] font-black text-cyan-100">{{ item.badge }}</span>
            </button>
          </div>
        </section>
      </nav>

      <div class="mt-5 rounded-lg border border-white/10 bg-white/6 p-4">
        <p class="m-0 text-xs font-black uppercase tracking-[.16em] text-cyan-200">SESSION</p>
        <h2 class="m-0 mt-2 text-xl font-black">快速動作</h2>
        <p class="m-0 mt-2 text-sm leading-6 text-slate-400">Dashboard、Stock Detail、Watchlist 的上下文都應該能一鍵帶進 AI Chat。</p>
        <div class="mt-4 grid grid-cols-2 gap-2">
          <button
            class="h-10 rounded-lg border border-cyan-300/35 bg-cyan-300/10 text-sm font-black text-cyan-50 transition hover:bg-cyan-300/20"
            type="button"
            @click="goToChat('請整理今天台股市場重點，包含大盤、熱門類股、自選股狀態與風險提醒。')"
          >
            今日摘要
          </button>
          <button
            class="h-10 rounded-lg bg-cyan-300 text-sm font-black text-slate-950 transition hover:bg-cyan-200"
            type="button"
            @click="goToChat('請根據我目前查看的市場、個股或自選股內容，給我下一步分析建議。')"
          >
            AI Chat
          </button>
        </div>
      </div>
    </div>
  </aside>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'

const props = defineProps({
  embedded: {
    type: Boolean,
    default: false,
  },
})

const route = useRoute()
const router = useRouter()

const asideClass = computed(() => {
  if (props.embedded) {
    return 'h-full w-full border-r border-slate-200 bg-slate-950 text-white'
  }
  return 'fixed inset-y-0 left-0 z-40 w-[300px] border-r border-slate-200 bg-slate-950 text-white max-xl:relative max-xl:inset-auto max-xl:w-auto max-xl:border-b max-xl:border-r-0'
})

const sections = [
  {
    title: '主頁面',
    items: [
      { label: 'Dashboard 首頁', to: '/' },
      { label: 'AI Chat 對話中心', to: '/chat', badge: 'AI' },
      { label: 'Sector / Topic 類股題材', to: '/sectors' },
    ],
  },
  {
    title: '個人頁面',
    items: [
      { label: 'Watchlist 自選股', to: '/watchlist' },
      { label: 'News / Insights 新聞觀察', to: '/news' },
      { label: 'Settings 使用者設定', to: '/settings' },
    ],
  },
]

function openCommandPalette() {
  window.dispatchEvent(new CustomEvent('open-stock-command-palette'))
}

function handleItem(item) {
  if (item.to) {
    router.push(item.to)
    return
  }
}

function goToChat(query) {
  router.push({ name: 'chat', query: { q: query } })
}

function isActive(item) {
  if (!item.to) return false
  if (typeof item.to === 'string') {
    if (item.to === '/') return route.path === '/'
    return route.path === item.to || route.path.startsWith(`${item.to}/`)
  }
  return route.path === item.to.path
}
</script>
