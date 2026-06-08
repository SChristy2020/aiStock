<template>
  <main class="min-h-screen bg-[#081016] text-slate-100">
    <div class="min-h-screen">
      <AppSidebar />
      <section class="min-w-0 xl:ml-[300px]">
        <DashboardHeader />

        <section class="border-y border-cyan-100/10 bg-[radial-gradient(circle_at_top_right,rgba(251,113,133,.16),transparent_25%),linear-gradient(135deg,rgba(8,16,22,.98),rgba(15,34,47,.92))] px-4 xl:px-8">
          <div class="mx-auto max-w-[1180px] py-10">
            <RouterLink class="text-sm font-black text-cyan-300 no-underline hover:text-cyan-100" to="/sectors">返回類股題材入口</RouterLink>
            <div class="mt-4 grid gap-8 lg:grid-cols-[minmax(0,1.2fr)_320px]">
              <div>
                <p class="m-0 text-sm font-black uppercase tracking-[.2em] text-cyan-300">Sector Analysis</p>
                <h1 class="m-0 mt-3 text-5xl font-black max-sm:text-4xl">{{ activeSector.name }}</h1>
                <p class="m-0 mt-4 max-w-3xl text-lg leading-8 text-slate-200/80">{{ activeSector.note }}</p>
              </div>

              <article class="rounded-[28px] border border-cyan-100/15 bg-slate-950/75 p-5 backdrop-blur">
                <span class="text-sm text-slate-400">研究結論</span>
                <strong class="mt-2 block text-3xl font-black text-white">{{ summaryLabel }}</strong>
                <p class="m-0 mt-3 leading-7 text-slate-300">{{ summaryBody }}</p>
                <div class="mt-5 grid grid-cols-2 gap-3">
                  <div class="rounded-2xl border border-cyan-100/10 bg-white/5 p-3">
                    <span class="text-sm text-slate-400">類股漲跌</span>
                    <strong class="mt-2 block text-2xl font-black" :class="activeSector.change >= 0 ? 'text-rose-300' : 'text-emerald-300'">{{ formatPercent(activeSector.change) }}</strong>
                  </div>
                  <div class="rounded-2xl border border-cyan-100/10 bg-white/5 p-3">
                    <span class="text-sm text-slate-400">成交權重</span>
                    <strong class="mt-2 block text-2xl font-black text-white">{{ activeSector.volume || '-' }}</strong>
                  </div>
                </div>
              </article>
            </div>
          </div>
        </section>

        <div class="px-4 py-10 xl:px-8">
          <div class="mx-auto grid w-full max-w-[1180px] gap-10">
            <section class="grid gap-6 xl:grid-cols-[minmax(0,1.1fr)_minmax(320px,.9fr)]">
              <div id="ai-reading">
                <SectionHeader eyebrow="Summary" title="類股摘要與結構" />
                <article class="rounded-[28px] border border-cyan-100/15 bg-slate-950/78 p-5">
                  <div class="grid gap-3 md:grid-cols-4">
                    <div v-for="card in summaryCards" :key="card.label" class="rounded-2xl border border-cyan-100/10 bg-white/5 p-4">
                      <span class="text-sm text-slate-400">{{ card.label }}</span>
                      <strong class="mt-2 block text-xl font-black text-white">{{ card.value }}</strong>
                      <p class="m-0 mt-2 text-sm leading-6 text-slate-300">{{ card.note }}</p>
                    </div>
                  </div>
                </article>
              </div>

              <div id="capital-flow">
                <SectionHeader eyebrow="Capital Flow" title="資金與輪動" />
                <article class="rounded-[28px] border border-cyan-100/15 bg-slate-950/78 p-5">
                  <div v-for="flow in capitalFlows" :key="flow.label" class="mb-4 last:mb-0">
                    <div class="mb-2 flex items-center justify-between gap-3 text-sm font-bold text-slate-300">
                      <span>{{ flow.label }}</span>
                      <span>{{ flow.value }}</span>
                    </div>
                    <div class="h-3 overflow-hidden rounded-full bg-slate-800">
                      <div class="h-full rounded-full" :class="flow.barClass" :style="{ width: `${flow.width}%` }"></div>
                    </div>
                    <p class="m-0 mt-2 text-sm leading-6 text-slate-400">{{ flow.note }}</p>
                  </div>
                </article>
              </div>
            </section>

            <section class="grid gap-6 xl:grid-cols-[minmax(0,1.1fr)_minmax(320px,.9fr)]">
              <div id="components">
                <SectionHeader eyebrow="Components" title="代表股與成分股" />
                <div class="overflow-hidden rounded-[28px] border border-cyan-100/15 bg-slate-950/78">
                  <div class="grid min-h-12 grid-cols-[1.1fr_.55fr_.55fr_1fr] items-center gap-3 border-b border-cyan-100/10 bg-slate-900/85 px-4 text-sm font-black text-slate-400 max-sm:grid-cols-[1fr_.7fr_.7fr]">
                    <span>股票</span>
                    <span class="text-right">股價</span>
                    <span class="text-right">漲跌</span>
                    <span class="max-sm:hidden">觀察重點</span>
                  </div>
                  <button
                    v-for="stock in componentStocks"
                    :key="stock.symbol"
                    class="grid min-h-16 w-full grid-cols-[1.1fr_.55fr_.55fr_1fr] items-center gap-3 border-b border-cyan-100/8 px-4 py-3 text-left transition last:border-b-0 hover:bg-cyan-300/8 max-sm:grid-cols-[1fr_.7fr_.7fr]"
                    type="button"
                    @click="viewStock(stock.symbol)"
                  >
                    <span>
                      <strong class="block text-lg text-white">{{ stock.symbol }}</strong>
                      <span class="text-sm text-slate-400">{{ stock.name }}</span>
                    </span>
                    <span class="text-right font-bold tabular-nums text-white">{{ stock.price }}</span>
                    <span class="text-right font-black tabular-nums" :class="stock.change.startsWith('-') ? 'text-emerald-300' : 'text-rose-300'">{{ stock.change }}</span>
                    <span class="text-sm leading-6 text-slate-300 max-sm:hidden">{{ stock.reason }}</span>
                  </button>
                </div>
              </div>

              <div>
                <SectionHeader eyebrow="Catalysts" title="題材與新聞催化" />
                <div class="grid gap-3">
                  <article v-for="item in catalystItems" :key="item.title" class="rounded-[24px] border border-cyan-100/15 bg-slate-950/78 p-4">
                    <div class="flex items-center justify-between gap-3 text-sm text-slate-400">
                      <span>{{ item.source }}</span>
                      <span>{{ item.time }}</span>
                    </div>
                    <strong class="mt-2 block text-lg text-white">{{ item.title }}</strong>
                    <p class="m-0 mt-2 leading-7 text-slate-300">{{ item.summary }}</p>
                  </article>
                </div>
              </div>
            </section>

            <section class="grid gap-6 xl:grid-cols-[minmax(0,.95fr)_minmax(0,1.05fr)]">
              <div id="hot-themes">
                <SectionHeader eyebrow="Related Themes" title="延伸題材" />
                <div class="grid gap-3 sm:grid-cols-2">
                  <button
                    v-for="topic in relatedTopics"
                    :key="topic"
                    class="min-h-20 rounded-[24px] border border-cyan-100/15 bg-slate-950/78 p-4 text-left font-black transition hover:border-cyan-300/40 hover:bg-cyan-300/10"
                    type="button"
                    @click="openTopic(topic)"
                  >
                    <span class="block text-xs uppercase tracking-[.16em] text-cyan-300">Topic</span>
                    <span class="mt-2 block text-lg text-white">{{ topic }}</span>
                  </button>
                </div>
              </div>

              <div>
                <SectionHeader eyebrow="AI Follow-up" title="AI 補充分析" />
                <article class="rounded-[28px] border border-cyan-100/15 bg-slate-950/78 p-5">
                  <p class="m-0 leading-7 text-slate-300">
                    AI 在這頁是補充研究，不取代結構化資訊。先看完類股結構與催化，再用 AI 追問資金延續性、代表股風險或同族群比較。
                  </p>
                  <div class="mt-4 grid gap-3">
                    <button
                      v-for="prompt in aiPrompts"
                      :key="prompt"
                      class="rounded-2xl border border-cyan-100/10 bg-white/5 px-4 py-3 text-left text-sm font-bold text-slate-100 transition hover:border-cyan-300/40 hover:bg-cyan-300/10"
                      type="button"
                      @click="askQuestion(prompt)"
                    >
                      {{ prompt }}
                    </button>
                  </div>
                </article>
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
import { RouterLink, useRouter } from 'vue-router'
import AppSidebar from '../components/AppSidebar.vue'
import DashboardHeader from '../components/DashboardHeader.vue'
import SectionHeader from '../components/home/SectionHeader.vue'
import { clamp, fallbackRelatedNews, formatPercent, normalizeSectors, normalizeTopics } from '../lib/sectorTopicData'
import { useAIContextStore } from '../features/ai-chat/composables/useAIContextStore'

const props = defineProps({
  sectorName: {
    type: String,
    default: '',
  },
})

const router = useRouter()
const aiContextStore = useAIContextStore()
const sectors = ref([])
const topics = ref([])
const rankings = ref({})
const selectedSectorName = ref('')

const activeSector = computed(() => sectors.value.find((sector) => sector.name === selectedSectorName.value) || sectors.value[0] || {})
const allStocks = computed(() => Object.values(rankings.value || {}).flat())
const componentStocks = computed(() => {
  const symbols = activeSector.value?.hotStocks || []
  const stocks = symbols.map((symbol) => allStocks.value.find((stock) => stock.symbol === symbol)).filter(Boolean)
  if (stocks.length) {
    return stocks.map((stock, index) => ({
      ...stock,
      reason: index === 0 ? '成交與帶動性最強，適合當成這個類股的觀察錨點。' : '用來確認資金是否從龍頭往次族群擴散。',
    }))
  }
  return symbols.map((symbol, index) => ({
    symbol,
    name: index === 0 ? '代表股' : '觀察股',
    price: '-',
    change: formatPercent(activeSector.value.change || 0),
    reason: index === 0 ? '目前仍是類股風向球。' : '適合搭配量價與輪動節奏追蹤。',
  }))
})

const summaryLabel = computed(() => {
  const change = Number(activeSector.value?.change) || 0
  if (change >= 1.5) return '偏強延伸'
  if (change >= 0) return '偏多震盪'
  return '資金降溫'
})

const summaryBody = computed(() => {
  const change = Number(activeSector.value?.change) || 0
  if (change >= 1.5) return `${activeSector.value.name} 目前不只是單一權值股撐盤，而是主軸題材仍有資金追價與擴散。`
  if (change >= 0) return `${activeSector.value.name} 仍有買盤承接，但更需要觀察是否有第二波成分股接棒。`
  return `${activeSector.value.name} 目前偏向整理與降溫，若沒有新催化，短線容易只剩個股表現。`
})

const summaryCards = computed(() => [
  {
    label: '領漲核心',
    value: (activeSector.value.hotStocks || [])[0] || '-',
    note: '先看龍頭是否維持量價結構，避免只剩尾盤拉抬。',
  },
  {
    label: '成交重心',
    value: activeSector.value.volume || '-',
    note: '用成交權重判斷今天的漲跌是否真的有資金參與。',
  },
  {
    label: '成分股數',
    value: `${activeSector.value.stockCount || activeSector.value.hotStocks?.length || 0} 檔`,
    note: '題材擴散越廣，越不像單一個股行情。',
  },
  {
    label: '拖累風險',
    value: Number(activeSector.value.change) >= 0 ? '中性' : '偏高',
    note: '若漲勢只靠少數股票，隔日波動容易放大。',
  },
])

const capitalFlows = computed(() => {
  const change = Number(activeSector.value?.change) || 0
  const stockCount = Number(activeSector.value?.stockCount) || 12
  return [
    {
      label: '量能延續性',
      value: activeSector.value.volume || '-',
      width: clamp(54 + change * 12),
      barClass: 'bg-cyan-300',
      note: '成交權重維持高檔時，類股延續性通常較佳。',
    },
    {
      label: '擴散程度',
      value: stockCount > 20 ? '偏廣' : '集中',
      width: clamp(36 + stockCount * 2.1),
      barClass: 'bg-rose-300',
      note: '觀察是否只有龍頭在漲，還是二三線成分股也同步轉強。',
    },
    {
      label: '輪動風險',
      value: change > 1.8 ? '偏高' : '中性',
      width: clamp(35 + Math.abs(change) * 15),
      barClass: 'bg-amber-300',
      note: '漲得越快，越要防守開高走低與隔日資金切換。',
    },
  ]
})

const catalystItems = computed(() => {
  const primary = activeSector.value.name || '類股'
  return fallbackRelatedNews.map((item, index) => ({
    ...item,
    title: index === 0 ? `${primary} 與主流資金連動仍高` : item.title,
    summary: index === 0 ? `${primary} 目前仍在市場主軸附近，重點是觀察代表股與次族群是否同步放量。` : item.title.includes(primary) ? item.summary : `${item.summary} 放到 ${primary} 上看，重點是確認題材是否真的能帶動整個族群。`,
  }))
})

const relatedTopics = computed(() => {
  const topicNames = topics.value
    .filter((topic) => (topic.sectors || []).includes(activeSector.value.name))
    .map((topic) => topic.name)
  const base = [activeSector.value.name, ...topicNames]
  return [...new Set(base)].slice(0, 6)
})

const aiPrompts = computed(() => {
  const name = activeSector.value.name || '這個類股'
  return [
    `請解讀 ${name} 類股目前是短線反彈還是趨勢延伸，並說明理由。`,
    `請幫我比較 ${name} 類股內的代表股與次族群，誰的續強機率比較高？`,
    `請整理 ${name} 類股近期的催化、風險與下週要追蹤的訊號。`,
  ]
})

watch(
  () => props.sectorName,
  (name) => {
    const decoded = name ? decodeURIComponent(name) : ''
    selectedSectorName.value = sectors.value.find((sector) => sector.name === decoded)?.name || sectors.value[0]?.name || ''
  },
  { immediate: true }
)

onMounted(fetchHomeData)

async function fetchHomeData() {
  try {
    const response = await fetch('/api/home')
    if (!response.ok) throw new Error(`Home API failed with ${response.status}`)
    const data = await response.json()
    sectors.value = normalizeSectors(data.sectors)
    topics.value = normalizeTopics(data.topics, sectors.value)
    rankings.value = data.rankings ?? {}
  } catch (error) {
    console.error('Failed to load sector data:', error)
    sectors.value = normalizeSectors([])
    topics.value = normalizeTopics([], sectors.value)
  } finally {
    const decoded = props.sectorName ? decodeURIComponent(props.sectorName) : ''
    selectedSectorName.value = sectors.value.find((sector) => sector.name === decoded)?.name || sectors.value[0]?.name || ''
  }
}

function viewStock(symbol) {
  router.push({ name: 'stock-detail', params: { symbol } })
}

function openTopic(topic) {
  router.push({ name: 'topic-detail', params: { topicName: topic } })
}

function askQuestion(prompt) {
  aiContextStore.openAIChatWithContext(router, {
    question: prompt,
    pageType: 'sector',
    entityType: 'sector',
    entityId: activeSector.name,
    sourceView: 'SectorTopicView',
    selectedSymbols: activeSector.stocks?.map((stock) => stock.symbol) || [],
    currentSector: activeSector.name,
  })
}
</script>
