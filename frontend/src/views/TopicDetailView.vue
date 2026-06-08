<template>
  <main class="min-h-screen bg-[#081016] text-slate-100">
    <div class="min-h-screen">
      <AppSidebar />
      <section class="min-w-0 xl:ml-[300px]">
        <DashboardHeader />

        <section class="border-y border-cyan-100/10 bg-[radial-gradient(circle_at_top_left,rgba(45,212,191,.16),transparent_30%),linear-gradient(135deg,rgba(8,16,22,.98),rgba(15,34,47,.92))] px-4 xl:px-8">
          <div class="mx-auto max-w-[1180px] py-10">
            <RouterLink class="text-sm font-black text-cyan-300 no-underline hover:text-cyan-100" to="/sectors">返回類股題材入口</RouterLink>
            <div class="mt-4 grid gap-8 lg:grid-cols-[minmax(0,1.2fr)_320px]">
              <div>
                <p class="m-0 text-sm font-black uppercase tracking-[.2em] text-cyan-300">Topic Analysis</p>
                <h1 class="m-0 mt-3 text-5xl font-black max-sm:text-4xl">{{ activeTopic.name }}</h1>
                <p class="m-0 mt-4 max-w-3xl text-lg leading-8 text-slate-200/80">{{ activeTopic.note }}</p>
              </div>

              <article class="rounded-[28px] border border-cyan-100/15 bg-slate-950/75 p-5 backdrop-blur">
                <span class="text-sm text-slate-400">題材熱度</span>
                <strong class="mt-2 block text-3xl font-black text-white">{{ activeTopic.heat || 0 }} 分</strong>
                <p class="m-0 mt-3 leading-7 text-slate-300">{{ topicSummary }}</p>
                <div class="mt-5 grid grid-cols-2 gap-3">
                  <div class="rounded-2xl border border-cyan-100/10 bg-white/5 p-3">
                    <span class="text-sm text-slate-400">題材漲跌</span>
                    <strong class="mt-2 block text-2xl font-black" :class="Number(activeTopic.change) >= 0 ? 'text-rose-300' : 'text-emerald-300'">{{ formatPercent(activeTopic.change || 0) }}</strong>
                  </div>
                  <div class="rounded-2xl border border-cyan-100/10 bg-white/5 p-3">
                    <span class="text-sm text-slate-400">資金熱區</span>
                    <strong class="mt-2 block text-2xl font-black text-white">{{ activeTopic.turnover || 0 }}%</strong>
                  </div>
                </div>
              </article>
            </div>
          </div>
        </section>

        <div class="px-4 py-10 xl:px-8">
          <div class="mx-auto grid w-full max-w-[1180px] gap-10">
            <section class="grid gap-6 xl:grid-cols-[minmax(0,1fr)_minmax(320px,1fr)]">
              <div>
                <SectionHeader eyebrow="Definition" title="題材定義與擴散度" />
                <article class="rounded-[28px] border border-cyan-100/15 bg-slate-950/78 p-5">
                  <div class="grid gap-3 md:grid-cols-3">
                    <div v-for="card in topicCards" :key="card.label" class="rounded-2xl border border-cyan-100/10 bg-white/5 p-4">
                      <span class="text-sm text-slate-400">{{ card.label }}</span>
                      <strong class="mt-2 block text-xl font-black text-white">{{ card.value }}</strong>
                      <p class="m-0 mt-2 text-sm leading-6 text-slate-300">{{ card.note }}</p>
                    </div>
                  </div>
                </article>
              </div>

              <div>
                <SectionHeader eyebrow="Flow" title="熱度與延續性" />
                <article class="rounded-[28px] border border-cyan-100/15 bg-slate-950/78 p-5">
                  <div v-for="flow in topicFlows" :key="flow.label" class="mb-4 last:mb-0">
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

            <section class="grid gap-6 xl:grid-cols-[minmax(0,1.05fr)_minmax(320px,.95fr)]">
              <div>
                <SectionHeader eyebrow="Beneficiaries" title="受惠類股與代表股" />
                <div class="grid gap-3">
                  <button
                    v-for="sector in relatedSectors"
                    :key="sector.name"
                    class="rounded-[24px] border border-cyan-100/15 bg-slate-950/78 p-4 text-left transition hover:border-cyan-300/40 hover:bg-cyan-300/10"
                    type="button"
                    @click="openSector(sector.name)"
                  >
                    <div class="flex items-start justify-between gap-3">
                      <div>
                        <strong class="block text-xl text-white">{{ sector.name }}</strong>
                        <p class="m-0 mt-2 leading-7 text-slate-300">{{ sector.note }}</p>
                      </div>
                      <span class="font-black tabular-nums" :class="Number(sector.change) >= 0 ? 'text-rose-300' : 'text-emerald-300'">{{ formatPercent(sector.change) }}</span>
                    </div>
                    <span class="mt-3 block text-sm font-bold text-cyan-200">代表股 {{ (sector.hotStocks || []).join(' / ') || '-' }}</span>
                  </button>
                </div>
              </div>

              <div>
                <SectionHeader eyebrow="News" title="新聞事件與延續性" />
                <div class="grid gap-3">
                  <article v-for="item in newsItems" :key="item.title" class="rounded-[24px] border border-cyan-100/15 bg-slate-950/78 p-4">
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

            <section class="grid gap-6 xl:grid-cols-[minmax(0,.9fr)_minmax(0,1.1fr)]">
              <div>
                <SectionHeader eyebrow="Stocks" title="代表股" />
                <div class="grid gap-3">
                  <button
                    v-for="stock in representativeStocks"
                    :key="stock.symbol"
                    class="rounded-[22px] border border-cyan-100/15 bg-slate-950/78 p-4 text-left transition hover:border-cyan-300/40 hover:bg-cyan-300/10"
                    type="button"
                    @click="viewStock(stock.symbol)"
                  >
                    <div class="flex items-center justify-between gap-3">
                      <div>
                        <strong class="block text-xl text-white">{{ stock.symbol }}</strong>
                        <span class="text-sm text-slate-400">{{ stock.name }}</span>
                      </div>
                      <span class="font-black tabular-nums" :class="stock.change.startsWith('-') ? 'text-emerald-300' : 'text-rose-300'">{{ stock.change }}</span>
                    </div>
                    <p class="m-0 mt-3 leading-7 text-slate-300">{{ stock.reason }}</p>
                  </button>
                </div>
              </div>

              <div>
                <SectionHeader eyebrow="AI Follow-up" title="AI 補充分析" />
                <article class="rounded-[28px] border border-cyan-100/15 bg-slate-950/78 p-5">
                  <p class="m-0 leading-7 text-slate-300">
                    題材頁先幫你看熱度、擴散與受惠族群，AI 則適合拿來追問題材是否退燒、哪一段供應鏈最受惠，以及該追蹤哪些代表股。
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
import { buildTopicDetail, clamp, fallbackRelatedNews, formatPercent, normalizeSectors, normalizeTopics } from '../lib/sectorTopicData'
import { useAIContextStore } from '../features/ai-chat/composables/useAIContextStore'

const props = defineProps({
  topicName: {
    type: String,
    default: '',
  },
})

const router = useRouter()
const aiContextStore = useAIContextStore()
const sectors = ref([])
const topics = ref([])
const rankings = ref({})
const selectedTopicName = ref('')

const activeTopic = computed(() => {
  const topic = topics.value.find((item) => item.name === selectedTopicName.value) || topics.value[0] || {}
  return buildTopicDetail(topic, sectors.value)
})
const allStocks = computed(() => Object.values(rankings.value || {}).flat())
const relatedSectors = computed(() => activeTopic.value.sectors || [])
const topicSummary = computed(() => {
  const heat = Number(activeTopic.value.heat) || 0
  if (heat >= 88) return `${activeTopic.value.name} 仍是主流題材，重點是觀察受惠股是否持續擴散到次族群。`
  if (heat >= 72) return `${activeTopic.value.name} 還有討論度，但需要更多事件催化才能維持強勢。`
  return `${activeTopic.value.name} 目前偏向整理或題材降溫，較適合搭配個股事件精選切入。`
})

const topicCards = computed(() => [
  {
    label: '關聯類股',
    value: `${relatedSectors.value.length} 個`,
    note: '看題材是否只有單一族群受惠，還是能往上下游擴散。',
  },
  {
    label: '題材熱度',
    value: `${activeTopic.value.heat || 0} 分`,
    note: '熱度高不代表一定能追價，但代表市場仍在關注。',
  },
  {
    label: '代表股票',
    value: (activeTopic.value.symbols || []).slice(0, 2).join(' / ') || '-',
    note: '先看代表股是否守住強勢，再決定是否研究次族群。',
  },
])

const topicFlows = computed(() => {
  const heat = Number(activeTopic.value.heat) || 0
  const change = Number(activeTopic.value.change) || 0
  return [
    {
      label: '題材熱度',
      value: `${heat} 分`,
      width: clamp(heat),
      barClass: 'bg-cyan-300',
      note: '高熱度代表市場焦點仍在，適合追蹤是否出現二次點火。',
    },
    {
      label: '擴散程度',
      value: relatedSectors.value.length > 1 ? '擴散中' : '集中',
      width: clamp(40 + relatedSectors.value.length * 16),
      barClass: 'bg-rose-300',
      note: '若能從龍頭擴散到中游零組件，通常更像趨勢題材。',
    },
    {
      label: '延續風險',
      value: change > 1.8 ? '偏高' : '中性',
      width: clamp(34 + Math.abs(change) * 18),
      barClass: 'bg-amber-300',
      note: '高檔題材若缺新消息，容易轉成震盪整理。',
    },
  ]
})

const representativeStocks = computed(() => {
  const matched = (activeTopic.value.symbols || [])
    .map((symbol) => allStocks.value.find((stock) => stock.symbol === symbol))
    .filter(Boolean)
  if (matched.length) {
    return matched.map((stock, index) => ({
      ...stock,
      reason: index === 0 ? '這檔通常是題材風向球，適合先看它的量價與法人動向。' : '可用來確認題材是否從龍頭往其他公司擴散。',
    }))
  }
  return (activeTopic.value.symbols || []).map((symbol, index) => ({
    symbol,
    name: index === 0 ? '代表股' : '受惠股',
    change: formatPercent(activeTopic.value.change || 0),
    reason: index === 0 ? '目前仍是這個題材的觀察重點。' : '可作為題材擴散度的參考。',
  }))
})

const newsItems = computed(() => fallbackRelatedNews.map((item, index) => ({
  ...item,
  title: index === 0 ? `${activeTopic.value.name} 題材仍維持市場討論度` : item.title,
  summary: index === 0 ? `${activeTopic.value.name} 的關鍵不是單日消息，而是相關股票是否能持續接棒與放量。` : `${item.title.includes(activeTopic.value.name) ? item.summary : item.summary} 放到 ${activeTopic.value.name} 上看，重點是確認這個事件會影響哪一段供應鏈。`,
})))

const aiPrompts = computed(() => {
  const name = activeTopic.value.name || '這個題材'
  return [
    `請分析 ${name} 題材目前的市場熱度、延續性與風險。`,
    `請比較 ${name} 題材內最值得追蹤的代表股與次族群。`,
    `請整理 ${name} 題材接下來一週要關注的事件與觀察指標。`,
  ]
})

watch(
  () => props.topicName,
  (name) => {
    const decoded = name ? decodeURIComponent(name) : ''
    selectedTopicName.value = topics.value.find((topic) => topic.name === decoded)?.name || topics.value[0]?.name || ''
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
    console.error('Failed to load topic data:', error)
    sectors.value = normalizeSectors([])
    topics.value = normalizeTopics([], sectors.value)
  } finally {
    const decoded = props.topicName ? decodeURIComponent(props.topicName) : ''
    selectedTopicName.value = topics.value.find((topic) => topic.name === decoded)?.name || topics.value[0]?.name || ''
  }
}

function openSector(sectorName) {
  router.push({ name: 'sector-detail', params: { sectorName } })
}

function viewStock(symbol) {
  router.push({ name: 'stock-detail', params: { symbol } })
}

function askQuestion(prompt) {
  aiContextStore.openAIChatWithContext(router, {
    question: prompt,
    pageType: 'topic',
    entityType: 'topic',
    entityId: activeTopic.name,
    sourceView: 'TopicDetailView',
    selectedSymbols: activeTopic.stocks?.map((stock) => stock.symbol) || [],
    currentTopic: activeTopic.name,
  })
}
</script>
