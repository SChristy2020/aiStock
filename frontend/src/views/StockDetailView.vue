<template>
  <main class="min-h-screen bg-[#f4f7fb] text-slate-950">
    <div class="min-h-screen">
      <AppSidebar />
      <section class="min-w-0 xl:ml-[300px]">
        <DashboardHeader />
        <div class="px-4 pb-14 pt-5 xl:px-8">
          <div class="mx-auto grid w-full max-w-[1440px] gap-5">
      <header class="flex flex-wrap items-end justify-between gap-4">
        <div>
          <RouterLink class="text-sm font-black text-cyan-700 no-underline hover:text-cyan-900" to="/">
            返回 Dashboard
          </RouterLink>
          <div class="mt-4 flex flex-wrap items-center gap-3">
            <h1 class="m-0 text-4xl font-black tracking-normal text-slate-950 max-sm:text-3xl">
              {{ detail.name || props.symbol }}
            </h1>
            <span class="rounded-md border border-slate-300 bg-white px-3 py-1 text-sm font-black text-slate-700">{{ props.symbol }}</span>
            <span class="rounded-md border border-cyan-200 bg-cyan-50 px-3 py-1 text-sm font-black text-cyan-800">{{ profile.industry || '產業資料待補' }}</span>
          </div>
          <p class="m-0 mt-2 text-base font-semibold text-slate-600">{{ profile.companyName || detail.name || '公司資料載入中' }}</p>
        </div>

        <div class="flex flex-wrap gap-2">
          <button class="h-10 rounded-lg border border-slate-300 bg-white px-4 text-sm font-black text-slate-700 transition hover:border-cyan-400 hover:bg-cyan-50" type="button" @click="addToWatchlist">
            加入自選
          </button>
          <button class="h-10 rounded-lg bg-slate-950 px-4 text-sm font-black text-white transition hover:bg-cyan-700" type="button" @click="askAi('analysis')">
            AI 分析
          </button>
        </div>
      </header>

      <div v-if="loading" class="rounded-lg border border-slate-200 bg-white p-10 text-center font-bold text-slate-500 shadow-sm">
        載入股票資料中...
      </div>

      <template v-else>
        <section class="grid grid-cols-[minmax(0,1.25fr)_minmax(320px,.75fr)] gap-4 max-xl:grid-cols-1">
          <article class="rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
            <div class="flex flex-wrap items-start justify-between gap-4">
              <div>
                <p class="m-0 text-xs font-black uppercase tracking-[.16em] text-cyan-700">Investment Dashboard</p>
                <div class="mt-4 flex flex-wrap items-end gap-3">
                  <strong class="text-6xl font-black tabular-nums tracking-normal text-slate-950 max-sm:text-5xl">{{ quote.price || '-' }}</strong>
                  <span class="pb-2 text-2xl font-black tabular-nums" :class="isDown ? 'text-emerald-600' : 'text-rose-600'">
                    {{ quote.change || '-' }} / {{ quote.changePercent || '-' }}
                  </span>
                </div>
              </div>
              <div class="rounded-lg border border-slate-200 bg-slate-50 p-3 text-sm font-bold text-slate-500">
                <span class="block">資料時間</span>
                <strong class="mt-1 block text-slate-950">{{ detail.updatedAt || '-' }}</strong>
                <span class="mt-1 block">{{ detail.source || 'TWSE + Yahoo Finance' }}</span>
              </div>
            </div>

            <div class="mt-6 grid grid-cols-4 gap-3 max-lg:grid-cols-2 max-sm:grid-cols-1">
              <MetricTile v-for="item in quoteTiles" :key="item.label" :label="item.label" :value="item.value" />
            </div>
          </article>

          <article class="rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
            <p class="m-0 text-xs font-black uppercase tracking-[.16em] text-cyan-700">AI Actions</p>
            <h2 class="m-0 mt-2 text-2xl font-black text-slate-950">下一步操作</h2>
            <div class="mt-4 grid gap-2">
              <button v-for="action in aiActions" :key="action.key" class="min-h-12 rounded-lg border border-slate-200 bg-slate-50 px-3 text-left text-sm font-black text-slate-700 transition hover:border-cyan-300 hover:bg-cyan-50 hover:text-slate-950" type="button" @click="askAi(action.key)">
                {{ action.label }}
              </button>
            </div>
            <p class="m-0 mt-4 rounded-lg border border-amber-200 bg-amber-50 p-3 text-sm font-semibold leading-6 text-amber-900">
              AI 分析會帶入目前股票、行情、基本資料與新聞摘要，並標示資料時間。
            </p>
          </article>
        </section>

        <section class="grid grid-cols-[minmax(0,1fr)_360px] gap-4 max-xl:grid-cols-1">
          <article class="rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
            <div class="mb-4 flex flex-wrap items-center justify-between gap-3">
              <div>
                <p class="m-0 text-xs font-black uppercase tracking-[.16em] text-cyan-700">Price Chart</p>
                <h2 class="m-0 mt-2 text-2xl font-black text-slate-950">K 線與成交量</h2>
              </div>
              <div class="flex rounded-lg border border-slate-200 bg-slate-50 p-1">
                <button
                  v-for="range in ranges"
                  :key="range"
                  class="h-9 rounded-md px-3 text-sm font-black transition"
                  :class="selectedRange === range ? 'bg-slate-950 text-white' : 'text-slate-500 hover:bg-white hover:text-slate-950'"
                  type="button"
                  @click="selectedRange = range"
                >
                  {{ range }}
                </button>
              </div>
            </div>
            <div ref="chartEl" class="h-[430px] w-full max-sm:h-[320px]" />
          </article>

          <aside class="grid content-start gap-4">
            <article class="rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
              <p class="m-0 text-xs font-black uppercase tracking-[.16em] text-cyan-700">Company Snapshot</p>
              <h2 class="m-0 mt-2 text-2xl font-black text-slate-950">基本資料摘要</h2>
              <div class="mt-4 grid gap-3">
                <InfoRow v-for="item in profileTiles" :key="item.label" :label="item.label" :value="item.value" />
              </div>
            </article>

            <article class="rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
              <p class="m-0 text-xs font-black uppercase tracking-[.16em] text-cyan-700">AI Quick View</p>
              <h2 class="m-0 mt-2 text-xl font-black text-slate-950">{{ detail.aiAnalysis?.rating || '觀察中' }}</h2>
              <p class="m-0 mt-3 text-sm font-semibold leading-6 text-slate-600">{{ detail.aiAnalysis?.summary || '等待資料整理。' }}</p>
              <div class="mt-4 flex flex-wrap gap-2">
                <span v-for="tag in detail.aiAnalysis?.tags || []" :key="tag" class="rounded-md border border-cyan-200 bg-cyan-50 px-2 py-1 text-xs font-black text-cyan-700">{{ tag }}</span>
              </div>
            </article>
          </aside>
        </section>

        <section class="rounded-lg border border-slate-200 bg-white shadow-sm">
          <div class="flex gap-1 overflow-x-auto border-b border-slate-200 p-2" role="tablist" aria-label="股票詳情分頁">
            <button
              v-for="tab in tabs"
              :key="tab.key"
              class="h-10 flex-none rounded-md px-4 text-sm font-black transition"
              :class="activeTab === tab.key ? 'bg-slate-950 text-white' : 'text-slate-500 hover:bg-slate-50 hover:text-slate-950'"
              type="button"
              @click="activeTab = tab.key"
            >
              {{ tab.label }}
            </button>
          </div>

          <div class="p-5">
            <div v-if="activeTab === 'overview'" class="grid grid-cols-3 gap-4 max-lg:grid-cols-1">
              <DataPanel title="財務摘要" :items="detail.fundamentals" />
              <DataPanel title="籌碼摘要" :items="detail.chips" />
              <DataPanel title="技術摘要" :items="detail.technicals" />
            </div>

            <div v-else-if="activeTab === 'profile'" class="grid grid-cols-2 gap-3 max-lg:grid-cols-1">
              <InfoRow v-for="item in fullProfileRows" :key="item.label" :label="item.label" :value="item.value" />
            </div>

            <DataPanel v-else-if="activeTab === 'financials'" title="財務" :items="detail.fundamentals" />
            <DataPanel v-else-if="activeTab === 'chips'" title="籌碼" :items="detail.chips" />

            <div v-else-if="activeTab === 'news'" class="grid gap-3">
              <article v-for="item in detail.news || []" :key="item.title" class="rounded-lg border border-slate-200 bg-slate-50 p-4">
                <div class="flex flex-wrap gap-2 text-xs font-black text-slate-500">
                  <span>{{ item.type }}</span>
                  <span>{{ item.date }}</span>
                </div>
                <h3 class="m-0 mt-2 text-lg font-black text-slate-950">{{ item.title }}</h3>
                <p class="m-0 mt-2 text-sm font-semibold leading-6 text-slate-600">{{ item.summary }}</p>
              </article>
            </div>

            <div v-else class="rounded-lg border border-cyan-200 bg-cyan-50 p-5">
              <h3 class="m-0 text-2xl font-black text-slate-950">AI 分析入口</h3>
              <p class="m-0 mt-3 max-w-3xl text-sm font-semibold leading-6 text-slate-700">
                資料時間：{{ detail.updatedAt || '-' }}。以下操作會將目前股票上下文帶入 AI Chat。
              </p>
              <div class="mt-4 flex flex-wrap gap-2">
                <button v-for="action in aiActions" :key="`tab-${action.key}`" class="h-10 rounded-lg bg-slate-950 px-4 text-sm font-black text-white transition hover:bg-cyan-700" type="button" @click="askAi(action.key)">
                  {{ action.label }}
                </button>
              </div>
            </div>
          </div>
        </section>
      </template>
          </div>
        </div>
      </section>
    </div>
  </main>
</template>

<script setup>
import * as echarts from 'echarts'
import { computed, defineComponent, h, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import AppSidebar from '../components/AppSidebar.vue'
import DashboardHeader from '../components/DashboardHeader.vue'
import { useAIContextStore } from '../features/ai-chat/composables/useAIContextStore'
import { addWatchlistStock } from '../lib/watchlistStorage'

const props = defineProps({
  symbol: {
    type: String,
    required: true,
  },
})

const router = useRouter()
const aiContextStore = useAIContextStore()
const loading = ref(true)
const detail = ref({})
const activeTab = ref('overview')
const selectedRange = ref('3M')
const chartEl = ref(null)
const chart = ref(null)
const ranges = ['1M', '3M', '6M']
const tabs = [
  { key: 'overview', label: '概覽' },
  { key: 'profile', label: '基本資料' },
  { key: 'financials', label: '財務' },
  { key: 'chips', label: '籌碼' },
  { key: 'news', label: '新聞' },
  { key: 'ai', label: 'AI 分析' },
]
const aiActions = [
  { key: 'analysis', label: 'AI 分析這檔股票' },
  { key: 'move', label: '解釋今天漲跌原因' },
  { key: 'fundamental', label: '整理基本面重點' },
]

const quote = computed(() => detail.value.quote || {})
const profile = computed(() => detail.value.profile || {})
const isDown = computed(() => String(quote.value.changePercent || quote.value.change || '').startsWith('-'))
const quoteTiles = computed(() => [
  { label: '開盤', value: quote.value.open || '-' },
  { label: '最高', value: quote.value.high || '-' },
  { label: '最低', value: quote.value.low || '-' },
  { label: '昨收', value: quote.value.previousClose || '-' },
  { label: '成交量', value: quote.value.volume || '-' },
  { label: '成交金額', value: quote.value.tradeValue || '-' },
  { label: '振幅', value: quote.value.amplitude || '-' },
  { label: '交易狀態', value: detail.value.marketStatus || '-' },
])
const profileTiles = computed(() => [
  { label: '市場別', value: detail.value.market || 'TWSE' },
  { label: '產業類別', value: profile.value.industry || '-' },
  { label: '股本', value: profile.value.capital || '-' },
  { label: '上市日期', value: profile.value.listedDate || '-' },
])
const fullProfileRows = computed(() => [
  { label: '股票代號', value: props.symbol },
  { label: '股票名稱', value: detail.value.name || '-' },
  { label: '公司全名', value: profile.value.companyName || '-' },
  { label: '市場別', value: detail.value.market || 'TWSE' },
  { label: '產業類別', value: profile.value.industry || '-' },
  { label: '主要業務', value: profile.value.business || '-' },
  { label: '股本', value: profile.value.capital || '-' },
  { label: '成立日期', value: profile.value.establishedDate || '-' },
  { label: '上市日期', value: profile.value.listedDate || '-' },
  { label: '董事長', value: profile.value.chairman || '-' },
  { label: '總經理', value: profile.value.generalManager || '-' },
  { label: '官方網站', value: profile.value.website || '-' },
  { label: '公司地址', value: profile.value.address || '-' },
])

const MetricTile = defineComponent({
  props: {
    label: { type: String, required: true },
    value: { type: String, default: '-' },
  },
  setup(tileProps) {
    return () => h('div', { class: 'rounded-lg border border-slate-200 bg-slate-50 p-4' }, [
      h('span', { class: 'text-sm font-bold text-slate-500' }, tileProps.label),
      h('strong', { class: 'mt-2 block text-xl font-black tabular-nums text-slate-950' }, tileProps.value),
    ])
  },
})

const InfoRow = defineComponent({
  props: {
    label: { type: String, required: true },
    value: { type: String, default: '-' },
  },
  setup(rowProps) {
    return () => h('div', { class: 'rounded-lg border border-slate-200 bg-slate-50 p-3' }, [
      h('span', { class: 'block text-xs font-black uppercase tracking-[.08em] text-slate-500' }, rowProps.label),
      h('strong', { class: 'mt-1 block break-words text-sm font-black leading-6 text-slate-950' }, rowProps.value || '-'),
    ])
  },
})

const DataPanel = defineComponent({
  props: {
    title: { type: String, required: true },
    items: { type: Array, default: () => [] },
  },
  setup(panelProps) {
    return () => h('section', { class: 'rounded-lg border border-slate-200 bg-slate-50 p-4' }, [
      h('h3', { class: 'm-0 text-xl font-black text-slate-950' }, panelProps.title),
      h('div', { class: 'mt-4 grid gap-2' }, (panelProps.items || []).map((item) => h('div', { class: 'flex items-start justify-between gap-4 border-b border-slate-200 pb-2 last:border-b-0 last:pb-0' }, [
        h('span', { class: 'text-sm font-bold text-slate-500' }, item.label),
        h('strong', { class: 'text-right text-sm font-black tabular-nums text-slate-950' }, item.value),
      ]))),
    ])
  },
})

onMounted(() => {
  loadDetail()
  window.addEventListener('resize', resizeChart)
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', resizeChart)
  chart.value?.dispose()
})

watch(() => props.symbol, loadDetail)
watch(selectedRange, renderChart)

async function loadDetail() {
  loading.value = true
  try {
    const response = await fetch(`/api/stocks/${encodeURIComponent(props.symbol)}`)
    if (!response.ok) throw new Error(`Stock detail API failed with ${response.status}`)
    detail.value = await response.json()
  } catch (error) {
    console.error('Failed to load stock detail:', error)
    detail.value = fallbackDetail(props.symbol)
  } finally {
    loading.value = false
    await nextTick()
    renderChart()
  }
}

function renderChart() {
  if (!chartEl.value) return
  if (!chart.value) chart.value = echarts.init(chartEl.value)

  const candles = (detail.value.candles || []).slice(-rangeLimit(selectedRange.value))
  if (!candles.length) {
    chart.value.setOption({ title: { text: '暫無 K 線資料', left: 'center', top: 'center', textStyle: { color: '#64748b' } }, xAxis: { show: false }, yAxis: { show: false }, series: [] }, true)
    return
  }

  chart.value.setOption({
    backgroundColor: 'transparent',
    grid: [
      { left: 48, right: 20, top: 24, height: '62%' },
      { left: 48, right: 20, top: '76%', height: '15%' },
    ],
    tooltip: { trigger: 'axis', axisPointer: { type: 'cross' } },
    xAxis: [
      { type: 'category', data: candles.map((item) => item.date), axisLine: { lineStyle: { color: '#cbd5e1' } }, axisLabel: { color: '#64748b' } },
      { type: 'category', gridIndex: 1, data: candles.map((item) => item.date), axisLabel: { show: false }, axisLine: { lineStyle: { color: '#cbd5e1' } } },
    ],
    yAxis: [
      { scale: true, splitLine: { lineStyle: { color: '#e2e8f0' } }, axisLabel: { color: '#64748b' } },
      { gridIndex: 1, splitLine: { show: false }, axisLabel: { color: '#64748b' } },
    ],
    dataZoom: [{ type: 'inside', xAxisIndex: [0, 1] }],
    series: [
      {
        name: '日 K',
        type: 'candlestick',
        data: candles.map((item) => [item.open, item.close, item.low, item.high]),
        itemStyle: { color: '#e11d48', color0: '#059669', borderColor: '#e11d48', borderColor0: '#059669' },
      },
      {
        name: '成交量',
        type: 'bar',
        xAxisIndex: 1,
        yAxisIndex: 1,
        data: candles.map((item) => item.volume),
        itemStyle: { color: 'rgba(8,145,178,.35)' },
      },
    ],
  }, true)
}

function resizeChart() {
  chart.value?.resize()
}

function rangeLimit(range) {
  return range === '1M' ? 24 : range === '6M' ? 130 : 66
}

function addToWatchlist() {
  const result = addWatchlistStock({
    symbol: props.symbol,
    name: detail.value.name || props.symbol,
    industry: profile.value.industry || '觀察中',
    price: quote.value.price || '-',
    changePercent: quote.value.changePercent || quote.value.change || '0.0%',
    thesis: `${detail.value.name || props.symbol} 已從個股頁加入自選，後續可搭配行情、新聞與 AI 分析持續追蹤。`,
    trigger: `留意 ${props.symbol} 是否延續目前的價格與量能結構`,
    signal: detail.value.aiAnalysis?.rating || '觀察中',
  })
  window.dispatchEvent(new CustomEvent('watchlist-updated'))
  window.alert(result.added ? `${props.symbol} 已加入自選清單` : `${props.symbol} 已經在自選清單中`)
}

function askAi(kind) {
  const prompts = {
    analysis: `請根據 ${props.symbol} ${detail.value.name || ''} 的基本資料、今日行情、近期財報和新聞，整理這檔股票目前的投資觀察重點。`,
    move: `請解釋 ${props.symbol} ${detail.value.name || ''} 今天漲跌的可能原因，並標示資料時間。`,
    fundamental: `請整理 ${props.symbol} ${detail.value.name || ''} 的基本面重點，包含產業、股本、財務摘要與需要追蹤的風險。`,
  }
  aiContextStore.openAIChatWithContext(router, {
    question: prompts[kind] || prompts.analysis,
    pageType: 'stock',
    entityType: 'stock',
    entityId: props.symbol,
    sourceView: 'StockDetailView',
    selectedSymbols: [props.symbol],
    entityContext: {
      symbol: props.symbol,
      name: detail.value.name || props.symbol,
      details: {
        industry: profile.value.industry || '',
      },
    },
    currentStock: props.symbol,
  })
}

function fallbackDetail(symbol) {
  return {
    symbol,
    name: symbol,
    market: 'TWSE',
    marketStatus: '無資料',
    updatedAt: '-',
    source: 'fallback',
    quote: { price: '-', change: '-', changePercent: '-', open: '-', high: '-', low: '-', previousClose: '-', volume: '-', tradeValue: '-', amplitude: '-' },
    profile: {},
    candles: [],
    fundamentals: [{ label: '資料狀態', value: '暫無資料' }],
    chips: [{ label: '資料狀態', value: '暫無資料' }],
    technicals: [{ label: '資料狀態', value: '暫無資料' }],
    news: [],
    aiAnalysis: { rating: '資料不足', summary: '目前無法取得股票資料。', tags: ['待更新'] },
  }
}
</script>
