<template>
  <div>
    <Teleport to="body">
      <div v-if="isOpen" class="fixed inset-0 z-50 bg-slate-950/60 p-4 backdrop-blur-sm" @click.self="closePalette">
        <section class="stock-command-palette mx-auto mt-[8vh] w-[min(760px,100%)] overflow-hidden rounded-lg border border-slate-200 bg-white shadow-2xl">
          <header class="stock-command-palette__header border-b border-slate-200 p-4">
            <label class="sr-only" for="stock-command-search">搜尋股票</label>
            <div class="grid grid-cols-[auto_1fr_auto] items-center gap-3">
              <span class="text-xl text-cyan-700">⌕</span>
              <input
                id="stock-command-search"
                ref="searchInput"
                v-model.trim="query"
                class="h-12 min-w-0 border-0 bg-transparent text-lg font-bold text-slate-950 outline-none placeholder:text-slate-400"
                placeholder="輸入代號或名稱，例如 2330、台積電"
                type="search"
                @keydown.down.prevent="moveSelection(1)"
                @keydown.up.prevent="moveSelection(-1)"
                @keydown.enter.prevent="chooseSelected"
                @keydown.esc.prevent="closePalette"
              />
              <button class="stock-command-palette__esc h-9 rounded-md border border-slate-300 px-3 text-sm font-black text-slate-600 hover:bg-slate-50" type="button" @click="closePalette">
                Esc
              </button>
            </div>
          </header>

          <div class="stock-command-palette__results max-h-[62vh] overflow-y-auto p-2">
            <p v-if="feedback" class="mx-2 mb-2 rounded-md border border-cyan-200 bg-cyan-50 px-4 py-3 text-sm font-bold text-cyan-800">{{ feedback }}</p>
            <div v-if="loading" class="px-4 py-8 text-center font-bold text-slate-500">搜尋中...</div>
            <div v-else-if="results.length === 0" class="px-4 py-8 text-center font-bold text-slate-500">找不到符合的股票</div>
            <article
              v-for="(stock, index) in results"
              :key="stock.symbol"
              class="stock-command-palette__item rounded-lg border px-4 py-3 transition"
              :class="index === selectedIndex ? 'stock-command-palette__item--active border-cyan-400 bg-cyan-50' : 'border-transparent hover:border-slate-200 hover:bg-slate-50'"
              @mouseenter="selectedIndex = index"
            >
              <button class="grid w-full grid-cols-[minmax(0,1fr)_auto] items-center gap-4 text-left max-sm:grid-cols-1" type="button" @click="viewStock(stock)">
                <span class="min-w-0">
                  <span class="flex flex-wrap items-center gap-2">
                    <strong class="stock-command-palette__primary text-xl leading-none font-black text-slate-950 max-sm:text-lg">{{ stock.symbol }}</strong>
                    <strong class="stock-command-palette__primary text-xl leading-none font-black text-slate-950 max-sm:text-lg">{{ stock.name }}</strong>
                    <span class="stock-command-palette__badge rounded-md border border-slate-200 bg-white px-2 py-0.5 text-[11px] font-black text-slate-500">{{ stock.market || 'TWSE' }}</span>
                    <span class="stock-command-palette__badge stock-command-palette__badge--accent rounded-md border border-cyan-200 bg-cyan-50 px-2 py-0.5 text-[11px] font-black text-cyan-700">{{ stock.industry || '產業資料待補' }}</span>
                  </span>
                  <span class="stock-command-palette__secondary mt-2 block truncate pr-4 text-sm font-semibold text-slate-500 max-sm:pr-0">{{ stock.companyName || stock.name }}</span>
                </span>
                <span class="flex items-center gap-3 max-sm:justify-between">
                <span class="min-w-[168px] text-right max-sm:min-w-0 max-sm:text-left">
                  <strong class="stock-command-palette__primary block text-2xl leading-none font-black tabular-nums text-slate-950 max-sm:text-xl">{{ stock.price || '-' }}</strong>
                  <span class="mt-1 block text-sm font-black tabular-nums" :class="isDown(stock.changePercent) ? 'text-emerald-600' : 'text-rose-600'">
                    {{ stock.change || '-' }}
                    <span class="text-slate-400">/</span>
                    {{ stock.changePercent || '-' }}
                  </span>
                </span>
                <span class="flex items-center gap-2 max-sm:flex-wrap max-sm:justify-end">
                  <button class="stock-command-palette__action rounded-md border border-cyan-200 bg-cyan-50 px-3 py-1.5 text-xs font-black text-cyan-800 transition hover:border-cyan-300 hover:bg-cyan-100" type="button" @click.stop="askAi(stock)">AI 分析</button>
                  <button class="stock-command-palette__action rounded-md border border-slate-200 bg-white px-3 py-1.5 text-xs font-black text-slate-700 transition hover:border-slate-300 hover:bg-slate-50" type="button" @click.stop="addToWatchlist(stock)">加入自選</button>
                </span>
                </span>
              </button>
              <div class="mt-3 flex flex-wrap items-center gap-2">
                <span class="stock-command-palette__hint rounded-md border border-slate-200 bg-white px-2.5 py-1 text-[11px] font-bold text-slate-600">Enter 查看詳情</span>
              </div>
            </article>
          </div>
        </section>
      </div>
    </Teleport>
  </div>
</template>

<script setup>
import { nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useAIContextStore } from '../features/ai-chat/composables/useAIContextStore'
import { addWatchlistStock } from '../lib/watchlistStorage'

const router = useRouter()
const aiContextStore = useAIContextStore()
const isOpen = ref(false)
const query = ref('')
const results = ref([])
const loading = ref(false)
const selectedIndex = ref(0)
const searchInput = ref(null)
const feedback = ref('')
let searchTimer = 0
let abortController = null
let feedbackTimer = 0

const fallbackResults = [
  { symbol: '2330', name: '台積電', companyName: '台灣積體電路製造股份有限公司', market: 'TWSE', industry: '半導體', price: '986.00', change: '+7.00', changePercent: '+0.72%' },
  { symbol: '2317', name: '鴻海', companyName: '鴻海精密工業股份有限公司', market: 'TWSE', industry: '電子零組件', price: '214.50', change: '+2.50', changePercent: '+1.18%' },
  { symbol: '2454', name: '聯發科', companyName: '聯發科技股份有限公司', market: 'TWSE', industry: '半導體', price: '1,295.00', change: '+15.00', changePercent: '+1.17%' },
  { symbol: '2308', name: '台達電', companyName: '台達電子工業股份有限公司', market: 'TWSE', industry: '電子零組件', price: '402.50', change: '-3.50', changePercent: '-0.86%' },
]

watch(query, () => {
  window.clearTimeout(searchTimer)
  searchTimer = window.setTimeout(searchStocks, 180)
})

onMounted(() => {
  window.addEventListener('keydown', handleGlobalKeydown)
  window.addEventListener('open-stock-command-palette', openPalette)
  results.value = fallbackResults
})

onBeforeUnmount(() => {
  window.removeEventListener('keydown', handleGlobalKeydown)
  window.removeEventListener('open-stock-command-palette', openPalette)
  window.clearTimeout(searchTimer)
  window.clearTimeout(feedbackTimer)
  abortController?.abort()
})

function handleGlobalKeydown(event) {
  const isCommand = event.ctrlKey || event.metaKey
  if (isCommand && event.key.toLowerCase() === 'k') {
    event.preventDefault()
    openPalette()
  }
  if (!isOpen.value && event.key === '/' && !isTypingTarget(event.target)) {
    event.preventDefault()
    openPalette()
  }
}

function isTypingTarget(target) {
  return ['INPUT', 'TEXTAREA', 'SELECT'].includes(target?.tagName) || target?.isContentEditable
}

async function openPalette() {
  isOpen.value = true
  await nextTick()
  searchInput.value?.focus()
  searchInput.value?.select()
  if (!query.value) {
    results.value = fallbackResults
  }
}

function closePalette() {
  isOpen.value = false
}

async function searchStocks() {
  selectedIndex.value = 0
  const keyword = query.value.trim()
  if (!keyword) {
    results.value = fallbackResults
    return
  }

  abortController?.abort()
  abortController = new AbortController()
  loading.value = true
  try {
    const response = await fetch(`/api/stocks/search?q=${encodeURIComponent(keyword)}`, { signal: abortController.signal })
    if (!response.ok) throw new Error(`Search failed with ${response.status}`)
    const payload = await response.json()
    results.value = Array.isArray(payload.results) ? payload.results : []
  } catch (error) {
    if (error.name !== 'AbortError') {
      const lowerKeyword = keyword.toLowerCase()
      results.value = fallbackResults.filter((item) => `${item.symbol} ${item.name} ${item.companyName}`.toLowerCase().includes(lowerKeyword))
    }
  } finally {
    loading.value = false
  }
}

function moveSelection(delta) {
  if (!results.value.length) return
  selectedIndex.value = (selectedIndex.value + delta + results.value.length) % results.value.length
}

function chooseSelected() {
  const stock = results.value[selectedIndex.value]
  if (stock) viewStock(stock)
}

function viewStock(stock) {
  closePalette()
  router.push({ name: 'stock-detail', params: { symbol: stock.symbol } })
}

function askAi(stock) {
  closePalette()
  aiContextStore.openAIChatWithContext(router, {
    question: `請根據 ${stock.symbol} ${stock.name} 的行情、產業、新聞與風險，整理目前投資觀察重點。`,
    pageType: 'stock',
    entityType: 'stock',
    entityId: stock.symbol,
    sourceView: 'StockCommandPalette',
    selectedSymbols: [stock.symbol],
    entityContext: {
      symbol: stock.symbol,
      name: stock.name,
      details: {
        industry: stock.industry || '',
      },
    },
    currentStock: stock.symbol,
  })
}

function addToWatchlist(stock) {
  const result = addWatchlistStock(stock)
  if (result.added) {
    setFeedback(`${stock.symbol} ${stock.name} 已加入自選股`)
    window.dispatchEvent(new CustomEvent('watchlist-updated'))
    return
  }

  setFeedback(result.reason === 'duplicate' ? `${stock.symbol} 已經在自選股裡` : '加入自選失敗')
}

function setFeedback(message) {
  feedback.value = message
  window.clearTimeout(feedbackTimer)
  feedbackTimer = window.setTimeout(() => {
    feedback.value = ''
  }, 2200)
}

function isDown(value) {
  return String(value || '').startsWith('-')
}
</script>

<style scoped>
:global([data-theme="dark"] .stock-command-palette) {
  border-color: rgba(148, 163, 184, 0.22);
  background: linear-gradient(180deg, #15202c 0%, #111927 100%);
  color: #e5eef8;
}

:global([data-theme="dark"] .stock-command-palette__header) {
  border-color: rgba(148, 163, 184, 0.18);
}

:global([data-theme="dark"] .stock-command-palette input) {
  color: #f8fafc !important;
}

:global([data-theme="dark"] .stock-command-palette input::placeholder) {
  color: #94a3b8 !important;
}

:global([data-theme="dark"] .stock-command-palette__esc) {
  border-color: rgba(148, 163, 184, 0.24) !important;
  color: #cbd5e1 !important;
  background: #1b2635;
}

:global([data-theme="dark"] .stock-command-palette__esc:hover) {
  background: #243244 !important;
}

:global([data-theme="dark"] .stock-command-palette__item:hover) {
  border-color: rgba(148, 163, 184, 0.2) !important;
  background: #1a2735 !important;
}

:global([data-theme="dark"] .stock-command-palette__item--active) {
  border-color: rgba(103, 232, 249, 0.45) !important;
  background: linear-gradient(180deg, rgba(8, 47, 73, 0.92), rgba(12, 74, 110, 0.78)) !important;
}

:global([data-theme="dark"] .stock-command-palette__primary) {
  color: #f8fafc !important;
}

:global([data-theme="dark"] .stock-command-palette__secondary) {
  color: #a8bbcf !important;
}

:global([data-theme="dark"] .stock-command-palette__badge) {
  border-color: rgba(148, 163, 184, 0.22) !important;
  background: #121b28 !important;
  color: #cbd5e1 !important;
}

:global([data-theme="dark"] .stock-command-palette__badge--accent) {
  border-color: rgba(103, 232, 249, 0.28) !important;
  background: rgba(8, 47, 73, 0.72) !important;
  color: #9be7f5 !important;
}

:global([data-theme="dark"] .stock-command-palette__hint) {
  border-color: rgba(148, 163, 184, 0.2) !important;
  background: #172231 !important;
  color: #d8e3ef !important;
}
</style>
