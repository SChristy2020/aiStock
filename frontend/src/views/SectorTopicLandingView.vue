<template>
  <main class="min-h-screen bg-[#081016] text-slate-100">
    <div class="min-h-screen">
      <AppSidebar />
      <section class="min-w-0 xl:ml-[300px]">
        <DashboardHeader />

        <section class="border-y border-cyan-100/10 bg-[linear-gradient(180deg,rgba(8,16,22,.98),rgba(10,20,29,.96))] px-4 xl:px-8">
          <div class="mx-auto w-full max-w-[1180px] py-5">
            <div class="flex flex-wrap items-center justify-between gap-3">
              <div>
                <p class="m-0 text-xs font-black uppercase tracking-[.22em] text-cyan-300">Sector Screener</p>
                <h1 class="m-0 mt-2 text-2xl font-black text-white">板塊圖選類股</h1>
              </div>
              <div class="flex flex-wrap gap-2">
                <span class="rounded-full border border-cyan-100/12 bg-white/5 px-3 py-1.5 text-xs font-black uppercase tracking-[.16em] text-slate-300">盤中研究</span>
                <span class="rounded-full border border-cyan-100/12 bg-white/5 px-3 py-1.5 text-xs font-black uppercase tracking-[.16em] text-slate-300">資金輪動</span>
                <span class="rounded-full border border-cyan-100/12 bg-white/5 px-3 py-1.5 text-xs font-black uppercase tracking-[.16em] text-slate-300">Heatmap</span>
              </div>
            </div>

            <div class="mt-4 grid gap-3 xl:grid-cols-[minmax(0,1.1fr)_220px_220px]">
              <div class="flex gap-2 rounded-2xl border border-cyan-100/10 bg-slate-900/75 p-1">
                <button
                  v-for="option in viewModes"
                  :key="option.value"
                  class="min-h-11 flex-1 rounded-xl px-4 text-sm font-black transition"
                  :class="viewMode === option.value ? activeViewModeClass : 'text-slate-300 hover:bg-white/6 hover:text-white'"
                  type="button"
                  @click="viewMode = option.value"
                >
                  {{ option.label }}
                </button>
              </div>

              <label class="grid gap-2 text-sm font-bold text-slate-300">
                市場範圍
                <select v-model="marketScope" class="h-12 rounded-2xl border border-cyan-100/20 bg-slate-900 px-3 text-white outline-none focus:border-cyan-300">
                  <option v-for="scope in marketScopes" :key="scope.value" :value="scope.value">{{ scope.label }}</option>
                </select>
              </label>

              <label class="grid gap-2 text-sm font-bold text-slate-300">
                排序條件
                <select v-model="rankingMode" class="h-12 rounded-2xl border border-cyan-100/20 bg-slate-900 px-3 text-white outline-none focus:border-cyan-300">
                  <option v-for="mode in rankingModes" :key="mode.value" :value="mode.value">{{ mode.label }}</option>
                </select>
              </label>
            </div>

            <div class="mt-3 grid gap-3 md:grid-cols-3">
              <div class="rounded-2xl border border-cyan-100/10 bg-white/5 px-4 py-3 text-sm">
                <span class="text-slate-400">視角</span>
                <strong class="mt-2 block text-base text-white">{{ currentModeLabel }}</strong>
              </div>
              <div class="rounded-2xl border border-cyan-100/10 bg-white/5 px-4 py-3 text-sm">
                <span class="text-slate-400">焦點</span>
                <strong class="mt-2 block break-words text-base text-white">{{ topEntry?.name || '-' }}</strong>
              </div>
              <div class="rounded-2xl border border-cyan-100/10 bg-white/5 px-4 py-3 text-sm">
                <span class="text-slate-400">主軸</span>
                <strong class="mt-2 block break-words text-base text-white">{{ rankingModeLabel }}</strong>
              </div>
            </div>
          </div>
        </section>

        <div class="px-4 py-10 xl:px-8">
          <div class="mx-auto grid w-full max-w-[1180px] gap-10">
            <section>
              <SectionHeader eyebrow="Heatmap" :title="viewMode === 'sector' ? '板塊圖選類股' : '題材熱區選主題'" />
              <div class="grid gap-4">
                <TreemapBoard
                  :nodes="treemapNodes"
                  :breadcrumb-label="selectedEntryName"
                  @select="handleTreemapSelect"
                  @back="clearTreemapFocus"
                />

                <article class="rounded-[28px] border border-cyan-100/15 bg-slate-900/70 p-5">
                  <div class="flex flex-wrap items-start justify-between gap-4">
                    <div>
                      <p class="m-0 text-sm font-black uppercase tracking-[.18em] text-cyan-300">重點{{ viewMode === 'sector' ? '類股' : '題材' }}</p>
                      <h2 class="m-0 mt-3 text-3xl font-black text-white">{{ focusEntry?.name || '等待資料' }}</h2>
                      <p class="m-0 mt-3 max-w-3xl leading-7 text-slate-300">{{ focusEntry?.note || '等待板塊資料更新。' }}</p>
                    </div>
                    <div class="flex flex-wrap gap-2">
                      <button
                        v-if="selectedEntryName"
                        class="min-h-10 rounded-full border border-slate-600 bg-white/5 px-4 text-sm font-black text-slate-200 transition hover:border-cyan-300/40 hover:text-white"
                        type="button"
                        @click="clearTreemapFocus"
                      >
                        返回全板塊
                      </button>
                      <button class="min-h-10 rounded-full border border-cyan-300/40 bg-cyan-300/15 px-4 text-sm font-black text-cyan-100 transition hover:bg-cyan-300/25" type="button" @click="openEntry(focusEntry)">
                        進入專業分析
                      </button>
                    </div>
                  </div>

                  <div class="mt-5 grid gap-3 md:grid-cols-3">
                    <div class="rounded-2xl border border-cyan-100/10 bg-white/5 p-4">
                      <span class="text-sm text-slate-400">主指標</span>
                      <strong class="mt-2 block text-2xl font-black text-white">{{ focusEntry?.display || '-' }}</strong>
                    </div>
                    <div class="rounded-2xl border border-cyan-100/10 bg-white/5 p-4">
                      <span class="text-sm text-slate-400">{{ viewMode === 'sector' ? '代表股' : '連動族群' }}</span>
                      <strong class="mt-2 block text-lg text-white">{{ focusEntry?.detail || '-' }}</strong>
                    </div>
                    <div class="rounded-2xl border border-cyan-100/10 bg-white/5 p-4">
                      <span class="text-sm text-slate-400">目前狀態</span>
                      <strong class="mt-2 block text-lg text-white">{{ selectedEntryName ? '已聚焦放大' : '全板塊總覽' }}</strong>
                    </div>
                  </div>
                </article>
              </div>
            </section>

            <section id="sector-ranking">
              <SectionHeader eyebrow="Ranking" :title="viewMode === 'sector' ? '類股排行' : '題材排行'" />
              <div class="overflow-hidden rounded-[28px] border border-cyan-100/15 bg-slate-950/78">
                <div class="grid min-h-12 grid-cols-[64px_minmax(150px,1fr)_120px_150px_180px] items-center gap-3 border-b border-cyan-100/10 bg-slate-900/85 px-4 text-sm font-black text-slate-400 max-md:grid-cols-[52px_minmax(120px,1fr)_104px_120px]">
                  <span>排名</span>
                  <span>{{ viewMode === 'sector' ? '類股' : '題材' }}</span>
                  <span class="text-right">{{ rankingValueTitle }}</span>
                  <span class="text-right">{{ viewMode === 'sector' ? '市場權重' : '熱度' }}</span>
                  <span class="max-md:hidden">觀察重點</span>
                </div>
                <div>
                  <button
                    v-for="(item, index) in rankedEntries"
                    :key="item.name"
                    class="grid min-h-16 w-full grid-cols-[64px_minmax(150px,1fr)_120px_150px_180px] items-center gap-3 border-b border-cyan-100/8 px-4 py-3 text-left transition last:border-b-0 hover:bg-cyan-300/8 max-md:grid-cols-[52px_minmax(120px,1fr)_104px_120px]"
                    type="button"
                    @click="openEntry(item)"
                  >
                    <span class="font-black text-slate-500">#{{ index + 1 }}</span>
                    <span>
                      <strong class="block text-lg text-white">{{ item.name }}</strong>
                      <span class="text-sm text-slate-400">{{ item.subLabel }}</span>
                    </span>
                    <span class="text-right font-black tabular-nums" :class="item.metric >= 0 ? 'text-rose-300' : 'text-emerald-300'">{{ item.display }}</span>
                    <span class="text-right text-sm font-bold text-slate-300">{{ item.secondary }}</span>
                    <span class="truncate text-sm text-slate-400 max-md:hidden">{{ item.note }}</span>
                  </button>
                </div>
              </div>
            </section>
          </div>
        </div>
      </section>
    </div>
  </main>
</template>

<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import AppSidebar from '../components/AppSidebar.vue'
import DashboardHeader from '../components/DashboardHeader.vue'
import SectionHeader from '../components/home/SectionHeader.vue'
import TreemapBoard from '../components/sector/TreemapBoard.vue'
import { useTheme } from '../composables/useTheme'
import { clamp, formatPercent, normalizeSectors, normalizeTopics, parseSignedNumber } from '../lib/sectorTopicData'

const router = useRouter()
const { isDark } = useTheme()

const viewMode = ref('sector')
const rankingMode = ref('capitalFlow')
const marketScope = ref('all')
const sectors = ref([])
const topics = ref([])
const rankings = ref({})
const selectedEntryName = ref('')

const viewModes = [
  { value: 'sector', label: '類股' },
  { value: 'topic', label: '題材' },
]

const rankingModes = [
  { value: 'gainers', label: '強勢排行' },
  { value: 'losers', label: '弱勢排行' },
  { value: 'turnover', label: '成交金額' },
  { value: 'capitalFlow', label: '資金流' },
  { value: 'heat', label: '熱度' },
]

const marketScopes = [
  { value: 'all', label: '全部市場' },
  { value: 'listed', label: '以上市為主' },
  { value: 'otc', label: '以上櫃為主' },
]

const currentModeLabel = computed(() => viewModes.find((item) => item.value === viewMode.value)?.label || '類股')
const rankingModeLabel = computed(() => rankingModes.find((item) => item.value === rankingMode.value)?.label || '強勢排行')
const allStocks = computed(() => Object.values(rankings.value || {}).flat())
const baseEntries = computed(() => {
  if (viewMode.value === 'topic') {
    return topics.value.map((topic) => ({
      kind: 'topic',
      name: topic.name,
      metric: Number(topic.change) || 0,
      heat: Number(topic.heat) || 0,
      turnover: Number(topic.turnover) || 0,
      breadth: (topic.sectors || []).length,
      note: topic.note,
      subLabel: (topic.sectors || []).join(' / ') || '關聯族群',
      secondary: `${topic.heat || 0} 分`,
      meta: `熱度 ${topic.heat || 0}`,
      detail: (topic.sectors || []).join(' / ') || '等待資料',
      symbols: topic.symbols || [],
      sectors: topic.sectors || [],
    }))
  }

  return sectors.value.map((sector) => ({
    kind: 'sector',
    name: sector.name,
    metric: Number(sector.change) || 0,
      turnover: Math.abs(parseSignedNumber(sector.volume)),
      breadth: Number(sector.stockCount) || (sector.hotStocks?.length || 0),
      heat: clamp(60 + (Number(sector.change) || 0) * 12 + (sector.hotStocks?.length || 0) * 6, 20, 99),
      note: sector.note,
      subLabel: `${sector.stockCount || sector.hotStocks?.length || 0} 檔成分股`,
    secondary: sector.volume || '-',
    meta: `代表股 ${(sector.hotStocks || []).join(' / ') || '-'}`,
    detail: (sector.hotStocks || []).join(' / ') || '等待資料',
    hotStocks: sector.hotStocks || [],
  }))
})

const scopedEntries = computed(() => {
  if (marketScope.value === 'all') return baseEntries.value

  if (marketScope.value === 'listed') {
    const filtered = baseEntries.value.filter((item) => item.turnover >= 12 || item.breadth >= 20)
    return filtered.length ? filtered : baseEntries.value
  }

  const filtered = baseEntries.value.filter((item) => item.turnover < 12 && item.breadth < 20)
  return filtered.length ? filtered : baseEntries.value.slice().reverse()
})

const sortedEntries = computed(() => {
  const entries = [...scopedEntries.value]
  const sortBy = rankingMode.value
  return entries.sort((left, right) => {
    if (sortBy === 'losers') return left.metric - right.metric
    if (sortBy === 'turnover' || sortBy === 'capitalFlow') return (right.turnover || 0) - (left.turnover || 0)
    if (sortBy === 'heat') return (right.heat || 0) - (left.heat || 0)
    return right.metric - left.metric
  })
})

const focusedEntries = computed(() => {
  if (!selectedEntryName.value) return sortedEntries.value
  const selected = sortedEntries.value.find((item) => item.name === selectedEntryName.value)
  return selected ? [selected] : sortedEntries.value
})

const heatmapItems = computed(() => sortedEntries.value.slice(0, 8).map((item) => ({
  ...item,
  display: rankingMode.value === 'heat' ? `${item.heat} 分` : rankingMode.value === 'turnover' || rankingMode.value === 'capitalFlow' ? item.secondary : formatPercent(item.metric),
})))
const treemapNodes = computed(() => focusedEntries.value.slice(0, selectedEntryName.value ? 1 : 14).map((item) => createTreemapNode(item)))
const rankedEntries = computed(() => sortedEntries.value.map((item) => ({
  ...item,
  display: rankingMode.value === 'heat' ? `${item.heat} 分` : rankingMode.value === 'turnover' || rankingMode.value === 'capitalFlow' ? item.secondary : formatPercent(item.metric),
})))
const topEntry = computed(() => heatmapItems.value[0] || null)
const focusEntry = computed(() => {
  if (selectedEntryName.value) {
    return rankedEntries.value.find((item) => item.name === selectedEntryName.value) || topEntry.value
  }
  return topEntry.value
})
const rankingValueTitle = computed(() => {
  if (rankingMode.value === 'turnover') return '成交'
  if (rankingMode.value === 'capitalFlow') return '資金'
  if (rankingMode.value === 'heat') return '熱度'
  return '漲跌'
})

const activeViewModeClass = computed(() => {
  if (isDark.value) return 'bg-cyan-900/80 text-cyan-100 ring-1 ring-cyan-400/35'
  return 'bg-cyan-300 text-slate-950'
})

onMounted(fetchHomeData)

watch(viewMode, () => {
  selectedEntryName.value = ''
})

watch([rankingMode, marketScope], () => {
  if (selectedEntryName.value && !sortedEntries.value.some((item) => item.name === selectedEntryName.value)) {
    selectedEntryName.value = ''
  }
})

async function fetchHomeData() {
  try {
    const response = await fetch('/api/home')
    if (!response.ok) throw new Error(`Home API failed with ${response.status}`)
    const data = await response.json()
    sectors.value = normalizeSectors(data.sectors)
    topics.value = normalizeTopics(data.topics, sectors.value)
    rankings.value = data.rankings ?? {}
  } catch (error) {
    console.error('Failed to load sector/topic data:', error)
    sectors.value = normalizeSectors([])
    topics.value = normalizeTopics([], sectors.value)
    rankings.value = {}
  }
}

function createTreemapNode(item) {
  const children = item.kind === 'sector' ? buildSectorChildren(item) : buildTopicChildren(item)
  return {
    name: item.name,
    value: nodeValue(item),
    metricLabel: rankingMode.value === 'heat' ? `${item.heat} 分` : formatPercent(item.metric),
    valueLabel: item.secondary,
    detail: item.detail,
    label: item.name,
    payload: item.kind === 'topic' ? { kind: 'topic', name: item.name } : { kind: 'sector', name: item.name },
    itemStyle: { color: metricColor(item.metric, 0.92) },
    children,
  }
}

function buildSectorChildren(item) {
  const symbols = item.hotStocks?.length ? item.hotStocks : [item.name]
  return symbols.map((symbol, index) => {
    const stock = allStocks.value.find((entry) => entry.symbol === symbol)
    const metric = extractPercent(stock?.change, item.metric)
    const label = stock
      ? `${stock.symbol} ${stock.name}\n${stock.change}`
      : `${symbol}\n${formatPercent(metric)}`
    return {
      name: stock ? `${stock.symbol} ${stock.name}` : symbol,
      value: Math.max(nodeValue(item) / (index + 1.8), 6),
      metricLabel: stock?.change || formatPercent(metric),
      valueLabel: stock?.price ? `${stock.price} 元` : item.secondary,
      detail: stock?.reason || '點擊查看該類股研究頁。',
      label,
      payload: { kind: 'sector', name: item.name, symbol: stock?.symbol || symbol },
      itemStyle: { color: metricColor(metric, 1) },
    }
  })
}

function buildTopicChildren(item) {
  const sectorsList = item.sectors?.length ? item.sectors : item.symbols || []
  return sectorsList.map((name, index) => ({
    name,
    value: Math.max(nodeValue(item) / (index + 1.6), 6),
    metricLabel: formatPercent(item.metric),
    valueLabel: item.secondary,
    detail: item.detail,
    label: `${name}\n${rankingMode.value === 'heat' ? `${item.heat} 分` : formatPercent(item.metric)}`,
    payload: { kind: 'topic', name: item.name },
    itemStyle: { color: metricColor(item.metric - index * 0.15, 0.96) },
  }))
}

function openEntry(item) {
  if (!item) return
  openPayload(item)
}

function handleTreemapSelect(item) {
  if (!item?.name) return
  selectedEntryName.value = item.name
}

function openPayload(item) {
  if (!item) return
  if (item.kind === 'topic') return router.push({ name: 'topic-detail', params: { topicName: item.name } })
  router.push({ name: 'sector-detail', params: { sectorName: item.name } })
}

function clearTreemapFocus() {
  selectedEntryName.value = ''
}

function nodeValue(item) {
  if (rankingMode.value === 'heat') return Math.max(item.heat || 0, 8)
  if (rankingMode.value === 'turnover' || rankingMode.value === 'capitalFlow') return Math.max(item.turnover || 0, 8)
  return Math.max((item.turnover || 0) + Math.abs(item.metric || 0) * 8 + (item.breadth || 0), 8)
}

function metricColor(metric, alpha = 1) {
  if (isDark.value) {
    if (metric >= 4) return `rgba(159, 18, 57, ${alpha})`
    if (metric >= 2) return `rgba(190, 24, 93, ${alpha})`
    if (metric >= 0) return `rgba(8, 47, 73, ${alpha})`
    if (metric >= -3) return `rgba(21, 128, 61, ${alpha})`
    return `rgba(20, 83, 45, ${alpha})`
  }

  if (metric >= 4) return `rgba(180, 38, 54, ${alpha})`
  if (metric >= 2) return `rgba(209, 109, 129, ${alpha})`
  if (metric >= 0) return `rgba(233, 242, 239, ${alpha})`
  if (metric >= -3) return `rgba(149, 210, 183, ${alpha})`
  return `rgba(77, 140, 82, ${alpha})`
}

function extractPercent(value, fallback = 0) {
  const parsed = Number(String(value ?? '').replace(/[^0-9+\-.]/g, ''))
  return Number.isFinite(parsed) ? parsed : Number(fallback) || 0
}
</script>
