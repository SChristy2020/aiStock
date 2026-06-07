<template>
  <div>
    <button
      class="fixed right-5 top-5 z-40 inline-flex h-11 items-center gap-2 rounded-lg border border-slate-300 bg-white px-3 text-sm font-black text-slate-800 shadow-lg shadow-slate-950/10 transition hover:border-cyan-400 hover:bg-cyan-50 max-sm:bottom-5 max-sm:top-auto"
      type="button"
      @click="openPalette"
    >
      <span class="text-base">⌕</span>
      <span>股票搜尋</span>
      <kbd class="rounded border border-slate-300 bg-slate-50 px-1.5 py-0.5 text-[11px] text-slate-500">Ctrl K</kbd>
    </button>

    <Teleport to="body">
      <div v-if="isOpen" class="fixed inset-0 z-50 bg-slate-950/60 p-4 backdrop-blur-sm" @click.self="closePalette">
        <section class="mx-auto mt-[8vh] w-[min(760px,100%)] overflow-hidden rounded-lg border border-slate-200 bg-white shadow-2xl">
          <header class="border-b border-slate-200 p-4">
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
              <button class="h-9 rounded-md border border-slate-300 px-3 text-sm font-black text-slate-600 hover:bg-slate-50" type="button" @click="closePalette">
                Esc
              </button>
            </div>
          </header>

          <div class="max-h-[62vh] overflow-y-auto p-2">
            <div v-if="loading" class="px-4 py-8 text-center font-bold text-slate-500">搜尋中...</div>
            <div v-else-if="results.length === 0" class="px-4 py-8 text-center font-bold text-slate-500">找不到符合的股票</div>
            <button
              v-for="(stock, index) in results"
              :key="stock.symbol"
              class="grid w-full grid-cols-[1fr_auto] gap-4 rounded-lg border px-4 py-3 text-left transition"
              :class="index === selectedIndex ? 'border-cyan-400 bg-cyan-50' : 'border-transparent hover:border-slate-200 hover:bg-slate-50'"
              type="button"
              @click="viewStock(stock)"
              @mouseenter="selectedIndex = index"
            >
              <span>
                <span class="flex flex-wrap items-center gap-2">
                  <strong class="text-lg font-black text-slate-950">{{ stock.symbol }} {{ stock.name }}</strong>
                  <span class="rounded-md border border-slate-200 bg-white px-2 py-0.5 text-xs font-black text-slate-500">{{ stock.market || 'TWSE' }}</span>
                  <span class="rounded-md border border-cyan-200 bg-cyan-50 px-2 py-0.5 text-xs font-black text-cyan-700">{{ stock.industry || '產業資料待補' }}</span>
                </span>
                <span class="mt-1 block text-sm font-semibold text-slate-500">{{ stock.companyName || stock.name }}</span>
              </span>
              <span class="text-right">
                <strong class="block font-black tabular-nums text-slate-950">{{ stock.price || '-' }}</strong>
                <span class="mt-1 block text-sm font-black tabular-nums" :class="isDown(stock.changePercent) ? 'text-emerald-600' : 'text-rose-600'">
                  {{ stock.change || '-' }} / {{ stock.changePercent || '-' }}
                </span>
              </span>
              <span class="col-span-2 flex flex-wrap gap-2">
                <span class="rounded-md border border-slate-200 bg-white px-2 py-1 text-xs font-bold text-slate-600">Enter 查看詳情</span>
                <span class="rounded-md border border-slate-200 bg-white px-2 py-1 text-xs font-bold text-slate-600">AI 分析</span>
                <span class="rounded-md border border-slate-200 bg-white px-2 py-1 text-xs font-bold text-slate-600">加入自選</span>
              </span>
            </button>
          </div>
        </section>
      </div>
    </Teleport>
  </div>
</template>

<script setup>
import { nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const isOpen = ref(false)
const query = ref('')
const results = ref([])
const loading = ref(false)
const selectedIndex = ref(0)
const searchInput = ref(null)
let searchTimer = 0
let abortController = null

const fallbackResults = [
  { symbol: '2330', name: '台積電', companyName: '台灣積體電路製造股份有限公司', market: 'TWSE', industry: '半導體', price: '-', change: '-', changePercent: '-' },
  { symbol: '2317', name: '鴻海', companyName: '鴻海精密工業股份有限公司', market: 'TWSE', industry: '電子零組件', price: '-', change: '-', changePercent: '-' },
  { symbol: '2454', name: '聯發科', companyName: '聯發科技股份有限公司', market: 'TWSE', industry: '半導體', price: '-', change: '-', changePercent: '-' },
  { symbol: '2308', name: '台達電', companyName: '台達電子工業股份有限公司', market: 'TWSE', industry: '電子零組件', price: '-', change: '-', changePercent: '-' },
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

function isDown(value) {
  return String(value || '').startsWith('-')
}
</script>
