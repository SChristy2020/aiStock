<template>
  <main class="min-h-screen bg-[linear-gradient(180deg,#0b1720_0%,#0e1c25_48%,#081016_100%)] text-slate-100">
    <AppHeader />

    <section class="mx-auto grid w-[min(1180px,calc(100%_-_32px))] gap-6 pb-16 pt-6">
      <div class="flex flex-wrap items-end justify-between gap-4">
        <div>
          <RouterLink class="text-sm font-bold text-cyan-200 no-underline hover:text-cyan-100" to="/">
            返回首頁
          </RouterLink>
          <div class="mt-4 flex flex-wrap items-center gap-3">
            <h1 class="m-0 text-4xl font-black tracking-normal text-white max-sm:text-3xl">
              {{ detail.name || '股票詳情' }}
            </h1>
            <span class="rounded-md border border-cyan-100/20 bg-cyan-300/10 px-3 py-1 text-sm font-black text-cyan-100">
              {{ symbol }}
            </span>
            <span class="rounded-md border border-slate-200/10 bg-white/6 px-3 py-1 text-sm font-bold text-slate-300">
              {{ detail.marketStatus || '延遲行情' }}
            </span>
          </div>
        </div>
        <div class="flex gap-2">
          <button class="rounded-md border border-cyan-100/15 bg-cyan-300/12 px-4 py-2 font-black text-cyan-100 transition hover:bg-cyan-300/20" type="button" @click="reload">
            重新整理
          </button>
          <button class="rounded-md border border-white/10 bg-white/8 px-4 py-2 font-black text-slate-100 transition hover:bg-white/12" type="button" @click="askAi">
            問 AI
          </button>
        </div>
      </div>

      <div v-if="loading" class="rounded-lg border border-cyan-100/15 bg-slate-950/72 p-8 text-center font-bold text-slate-300">
        載入股票資料中...
      </div>

      <div v-else class="grid gap-6">
        <section class="grid grid-cols-[1.1fr_0.9fr] gap-6 max-lg:grid-cols-1">
          <div class="rounded-lg border border-cyan-100/15 bg-slate-950/74 p-5 shadow-2xl shadow-black/25">
            <div class="flex flex-wrap items-start justify-between gap-4">
              <div>
                <p class="m-0 text-sm font-bold uppercase text-slate-400">即時 / 延遲行情</p>
                <div class="mt-2 flex flex-wrap items-baseline gap-3">
                  <span class="text-5xl font-black tabular-nums text-white max-sm:text-4xl">{{ quote.price }}</span>
                  <span class="text-xl font-black tabular-nums" :class="quote.changePercent?.startsWith('-') ? 'text-emerald-300' : 'text-red-300'">
                    {{ quote.change }} / {{ quote.changePercent }}
                  </span>
                </div>
              </div>
              <div class="text-right text-sm font-semibold text-slate-400">
                <p class="m-0">更新 {{ detail.updatedAt || '-' }}</p>
                <p class="m-0 mt-1">{{ detail.source || 'TWSE / Yahoo Finance' }}</p>
              </div>
            </div>
            <div class="mt-6 grid grid-cols-4 gap-3 max-sm:grid-cols-2">
              <div v-for="item in quoteStats" :key="item.label" class="rounded-md border border-white/8 bg-white/6 p-3">
                <p class="m-0 text-xs font-bold text-slate-400">{{ item.label }}</p>
                <p class="m-0 mt-2 text-lg font-black tabular-nums text-slate-100">{{ item.value }}</p>
              </div>
            </div>
          </div>

          <div class="rounded-lg border border-cyan-100/15 bg-slate-950/74 p-5 shadow-2xl shadow-black/25">
            <p class="m-0 text-sm font-bold uppercase text-slate-400">AI 股票分析</p>
            <h2 class="m-0 mt-2 text-2xl font-black text-white">{{ detail.aiAnalysis?.rating || '觀察中' }}</h2>
            <p class="mt-3 leading-7 text-slate-300">{{ detail.aiAnalysis?.summary }}</p>
            <div class="mt-4 flex flex-wrap gap-2">
              <span v-for="tag in detail.aiAnalysis?.tags || []" :key="tag" class="rounded-md border border-cyan-100/15 bg-cyan-300/10 px-3 py-1 text-sm font-bold text-cyan-100">
                {{ tag }}
              </span>
            </div>
          </div>
        </section>

        <section class="rounded-lg border border-cyan-100/15 bg-slate-950/74 p-5 shadow-2xl shadow-black/25">
          <div class="mb-4 flex flex-wrap items-center justify-between gap-3">
            <div>
              <p class="m-0 text-sm font-bold uppercase text-slate-400">K 線圖</p>
              <h2 class="m-0 mt-1 text-2xl font-black text-white">日 K 與成交量</h2>
            </div>
            <div class="flex rounded-lg border border-white/10 bg-white/6 p-1">
              <button
                v-for="range in ranges"
                :key="range"
                class="rounded-md px-3 py-1.5 text-sm font-black transition"
                :class="selectedRange === range ? 'bg-cyan-300/20 text-cyan-100' : 'text-slate-400 hover:text-white'"
                type="button"
                @click="selectedRange = range"
              >
                {{ range }}
              </button>
            </div>
          </div>
          <div ref="chartEl" class="h-[420px] w-full max-sm:h-[340px]" />
        </section>

        <section class="grid grid-cols-3 gap-6 max-lg:grid-cols-1">
          <InfoPanel title="基本面" :items="detail.fundamentals" />
          <InfoPanel title="籌碼面" :items="detail.chips" />
          <InfoPanel title="技術面" :items="detail.technicals" />
        </section>

        <section class="rounded-lg border border-cyan-100/15 bg-slate-950/74 p-5 shadow-2xl shadow-black/25">
          <div class="mb-4 flex items-center justify-between gap-3">
            <div>
              <p class="m-0 text-sm font-bold uppercase text-slate-400">News / Events</p>
              <h2 class="m-0 mt-1 text-2xl font-black text-white">新聞 / 法說 / 財報摘要</h2>
            </div>
          </div>
          <div class="grid gap-3">
            <article v-for="item in detail.news || []" :key="item.title" class="rounded-md border border-white/8 bg-white/6 p-4">
              <div class="flex flex-wrap items-center gap-2 text-xs font-black text-slate-400">
                <span>{{ item.type }}</span>
                <span>{{ item.date }}</span>
              </div>
              <h3 class="m-0 mt-2 text-lg font-black text-white">{{ item.title }}</h3>
              <p class="m-0 mt-2 leading-7 text-slate-300">{{ item.summary }}</p>
            </article>
          </div>
        </section>
      </div>
    </section>
  </main>
</template>

<script setup>
import * as echarts from 'echarts'
import { computed, defineComponent, h, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import AppHeader from '../components/home/AppHeader.vue'

const props = defineProps({
  symbol: {
    type: String,
    required: true,
  },
})

const router = useRouter()
const chartEl = ref(null)
const chart = ref(null)
const detail = ref({})
const loading = ref(true)
const selectedRange = ref('3M')
const ranges = ['1M', '3M', '6M']

const symbol = computed(() => props.symbol)
const quote = computed(() => detail.value.quote || {})
const quoteStats = computed(() => [
  { label: '開盤', value: quote.value.open || '-' },
  { label: '最高', value: quote.value.high || '-' },
  { label: '最低', value: quote.value.low || '-' },
  { label: '成交量', value: quote.value.volume || '-' },
  { label: '昨收', value: quote.value.previousClose || '-' },
  { label: '成交值', value: quote.value.tradeValue || '-' },
  { label: '振幅', value: quote.value.amplitude || '-' },
  { label: '市場', value: detail.value.market || 'TWSE' },
])

const InfoPanel = defineComponent({
  props: {
    title: { type: String, required: true },
    items: { type: Array, default: () => [] },
  },
  setup(panelProps) {
    return () => h('section', { class: 'rounded-lg border border-cyan-100/15 bg-slate-950/74 p-5 shadow-2xl shadow-black/25' }, [
      h('h2', { class: 'm-0 text-2xl font-black text-white' }, panelProps.title),
      h('div', { class: 'mt-4 grid gap-3' }, panelProps.items.map((item) => h('div', { class: 'flex items-start justify-between gap-4 rounded-md border border-white/8 bg-white/6 p-3' }, [
        h('span', { class: 'text-sm font-bold text-slate-400' }, item.label),
        h('span', { class: 'text-right font-black tabular-nums text-slate-100' }, item.value),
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
    if (!response.ok) {
      throw new Error(`Stock detail API failed with ${response.status}`)
    }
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

function reload() {
  loadDetail()
}

function askAi() {
  router.push({
    name: 'chat',
    query: { q: `請幫我分析 ${props.symbol} ${detail.value.name || ''} 的行情、K 線、基本面、籌碼面、技術面與新聞` },
  })
}

function renderChart() {
  if (!chartEl.value || !detail.value.candles?.length) return
  if (!chart.value) {
    chart.value = echarts.init(chartEl.value)
  }

  const candles = detail.value.candles.slice(-rangeLimit(selectedRange.value))
  const dates = candles.map((item) => item.date)
  const candleValues = candles.map((item) => [item.open, item.close, item.low, item.high])
  const volumes = candles.map((item) => item.volume)

  chart.value.setOption({
    backgroundColor: 'transparent',
    grid: [
      { left: 42, right: 24, top: 20, height: '62%' },
      { left: 42, right: 24, top: '76%', height: '16%' },
    ],
    tooltip: { trigger: 'axis', axisPointer: { type: 'cross' } },
    xAxis: [
      { type: 'category', data: dates, boundaryGap: true, axisLine: { lineStyle: { color: '#334155' } }, axisLabel: { color: '#94a3b8' } },
      { type: 'category', gridIndex: 1, data: dates, boundaryGap: true, axisLabel: { show: false }, axisLine: { lineStyle: { color: '#334155' } } },
    ],
    yAxis: [
      { scale: true, splitLine: { lineStyle: { color: 'rgba(148,163,184,.14)' } }, axisLabel: { color: '#94a3b8' } },
      { gridIndex: 1, splitLine: { show: false }, axisLabel: { color: '#94a3b8' } },
    ],
    dataZoom: [{ type: 'inside', xAxisIndex: [0, 1] }],
    series: [
      {
        name: '日 K',
        type: 'candlestick',
        data: candleValues,
        itemStyle: { color: '#f87171', color0: '#34d399', borderColor: '#f87171', borderColor0: '#34d399' },
      },
      {
        name: '成交量',
        type: 'bar',
        xAxisIndex: 1,
        yAxisIndex: 1,
        data: volumes,
        itemStyle: { color: 'rgba(103,232,249,.45)' },
      },
    ],
  })
}

function resizeChart() {
  chart.value?.resize()
}

function rangeLimit(range) {
  return range === '1M' ? 24 : range === '6M' ? 130 : 66
}

function fallbackDetail(stockSymbol) {
  return {
    symbol: stockSymbol,
    name: stockSymbol,
    market: 'TWSE',
    marketStatus: '延遲行情',
    quote: { price: '-', change: '-', changePercent: '-', open: '-', high: '-', low: '-', volume: '-', previousClose: '-', tradeValue: '-', amplitude: '-' },
    candles: [],
    fundamentals: [{ label: '資料狀態', value: '暫無資料' }],
    chips: [{ label: '資料狀態', value: '暫無資料' }],
    technicals: [{ label: '資料狀態', value: '暫無資料' }],
    news: [{ type: '系統', date: '-', title: '資料讀取失敗', summary: '目前無法取得股票詳情資料，請稍後再試。' }],
    aiAnalysis: { rating: '資料不足', summary: '目前缺少行情資料，暫不產生分析結論。', tags: ['觀察'] },
  }
}
</script>
