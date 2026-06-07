<template>
  <main class="min-h-screen bg-[#081016] text-slate-100">
    <div class="min-h-screen">
      <AppSidebar />
      <section class="border-y border-cyan-100/10 bg-[linear-gradient(135deg,rgba(8,16,22,.98),rgba(15,34,47,.92)),url('https://images.unsplash.com/photo-1642790106117-e829e14a795f?auto=format&fit=crop&w=1800&q=80')] bg-cover bg-center px-4 xl:ml-[300px] xl:px-8">
        <div class="mx-auto grid w-full max-w-[1180px] grid-cols-[minmax(0,1fr)_320px] gap-8 py-10 max-lg:grid-cols-1">
        <div>
          <p class="m-0 text-sm font-black uppercase tracking-[.2em] text-cyan-300">Sector & Topic</p>
          <h1 class="mb-4 mt-3 text-5xl font-black max-sm:text-4xl">類股 / 主題</h1>
          <p class="m-0 max-w-3xl text-lg leading-8 text-slate-200/80">
            從類股強弱、成分股、近期題材與資金流向交叉檢查，快速判斷現在市場把注意力放在哪裡。
          </p>
        </div>
        <div class="self-end rounded-lg border border-cyan-100/15 bg-slate-950/75 p-4 backdrop-blur">
          <label class="mb-2 block text-sm font-bold text-slate-300" for="sector-select">選擇類股</label>
          <select
            id="sector-select"
            class="h-12 w-full rounded-lg border border-cyan-100/20 bg-slate-900 px-3 font-bold text-white outline-none focus:border-cyan-300"
            :value="selectedSectorName"
            @change="selectSector($event.target.value)"
          >
            <option v-for="sector in sectors" :key="sector.name" :value="sector.name">{{ sector.name }}</option>
          </select>
        </div>
      </div>
      </section>

      <div class="min-w-0 px-4 py-10 xl:ml-[300px] xl:px-8">
        <div class="mx-auto w-full max-w-[1180px]">
        <section id="sector-ranking" class="mb-10">
        <SectionHeader eyebrow="Sector Ranking" title="類股排行" />
        <div class="overflow-hidden rounded-lg border border-cyan-100/15 bg-slate-950/78">
          <div class="grid min-h-12 grid-cols-[64px_minmax(140px,1fr)_120px_120px_140px] items-center gap-3 border-b border-cyan-100/10 bg-slate-900/80 px-4 text-sm font-black text-slate-400 max-md:grid-cols-[52px_minmax(120px,1fr)_96px_96px]">
            <span>排名</span>
            <span>類股</span>
            <span class="text-right">漲跌</span>
            <span class="text-right">資金</span>
            <span class="max-md:hidden">熱門成分</span>
          </div>
          <div class="max-h-[328px] overflow-y-auto [scrollbar-color:rgba(103,232,249,.55)_rgba(15,23,42,.65)] [scrollbar-width:thin]">
            <button
              v-for="(sector, index) in rankedSectors"
              :key="sector.name"
              class="grid min-h-14 w-full grid-cols-[64px_minmax(140px,1fr)_120px_120px_140px] items-center gap-3 border-b border-cyan-100/8 px-4 py-3 text-left transition last:border-b-0 hover:bg-cyan-300/8 max-md:grid-cols-[52px_minmax(120px,1fr)_96px_96px]"
              :class="sector.name === selectedSectorName ? 'bg-cyan-300/12 text-white' : 'text-slate-200'"
              type="button"
              @click="selectSector(sector.name)"
            >
              <span class="font-black text-slate-400">#{{ index + 1 }}</span>
              <strong class="truncate text-lg font-black">{{ sector.name }}</strong>
              <span class="text-right font-black tabular-nums" :class="sector.change >= 0 ? 'text-red-300' : 'text-emerald-300'">
                {{ formatPercent(sector.change) }}
              </span>
              <span class="text-right text-sm font-bold text-slate-300">{{ sector.volume }}</span>
              <span class="truncate text-sm text-slate-400 max-md:hidden">{{ sector.hotStocks?.join(' / ') || '-' }}</span>
            </button>
          </div>
        </div>
      </section>

      <section class="mb-10 grid grid-cols-[minmax(0,1.1fr)_minmax(320px,.9fr)] gap-6 max-lg:grid-cols-1">
        <div id="components">
          <SectionHeader eyebrow="Components" title="類股內成分股" />
          <div class="overflow-hidden rounded-lg border border-cyan-100/15 bg-slate-950/78">
            <div class="grid min-h-12 grid-cols-[1fr_.6fr_.6fr_1fr] items-center gap-3 border-b border-cyan-100/10 px-4 text-sm font-black text-slate-400 max-sm:grid-cols-[1fr_.7fr_.7fr]">
              <span>股票</span>
              <span class="text-right">股價</span>
              <span class="text-right">漲跌</span>
              <span class="max-sm:hidden">觀察重點</span>
            </div>
            <div
              v-for="stock in componentStocks"
              :key="stock.symbol"
              class="grid min-h-16 grid-cols-[1fr_.6fr_.6fr_1fr] items-center gap-3 border-b border-cyan-100/8 px-4 py-3 last:border-b-0 max-sm:grid-cols-[1fr_.7fr_.7fr]"
            >
              <span>
                <strong class="block text-lg text-white">{{ stock.symbol }}</strong>
                <span class="text-sm text-slate-400">{{ stock.name }}</span>
              </span>
              <span class="text-right font-bold tabular-nums">{{ stock.price }}</span>
              <span class="text-right font-black tabular-nums" :class="stock.change.startsWith('-') ? 'text-emerald-300' : 'text-red-300'">{{ stock.change }}</span>
              <span class="text-sm leading-6 text-slate-300 max-sm:hidden">{{ stock.reason }}</span>
            </div>
          </div>
        </div>

        <div id="ai-reading">
          <SectionHeader eyebrow="AI Reading" title="AI 類股解讀" />
          <article class="rounded-lg border border-cyan-100/15 bg-slate-950/78 p-5">
            <div class="flex items-start justify-between gap-4">
              <div>
                <h2 class="m-0 text-3xl font-black">{{ activeSector.name }}</h2>
                <p class="mt-3 leading-7 text-slate-300">{{ activeSector.note }}</p>
              </div>
              <strong class="text-3xl font-black tabular-nums" :class="activeSector.change >= 0 ? 'text-red-300' : 'text-emerald-300'">
                {{ formatPercent(activeSector.change) }}
              </strong>
            </div>
            <div class="mt-5 grid grid-cols-3 gap-3 max-sm:grid-cols-1">
              <div class="rounded-lg border border-cyan-100/10 bg-white/6 p-3">
                <span class="text-sm text-slate-400">盤面結論</span>
                <strong class="mt-2 block text-lg">{{ activeSector.change >= 1 ? '強勢延伸' : activeSector.change >= 0 ? '偏多震盪' : '資金降溫' }}</strong>
              </div>
              <div class="rounded-lg border border-cyan-100/10 bg-white/6 p-3">
                <span class="text-sm text-slate-400">熱門成分</span>
                <strong class="mt-2 block text-lg">{{ activeSector.hotStocks?.join(' / ') || '-' }}</strong>
              </div>
              <div class="rounded-lg border border-cyan-100/10 bg-white/6 p-3">
                <span class="text-sm text-slate-400">追蹤重點</span>
                <strong class="mt-2 block text-lg">量能與輪動</strong>
              </div>
            </div>
            <button class="mt-5 min-h-11 rounded-lg border border-cyan-300/40 bg-cyan-300/15 px-4 font-black text-cyan-100 transition hover:bg-cyan-300/25" type="button" @click="askSector">
              問 AI 這個類股
            </button>
          </article>
        </div>
      </section>

      <section class="grid grid-cols-2 gap-6 pb-12 max-lg:grid-cols-1">
        <div id="hot-themes">
          <SectionHeader eyebrow="Hot Themes" title="近期熱門題材" />
          <div class="grid grid-cols-2 gap-3 max-sm:grid-cols-1">
            <button
              v-for="topic in relatedTopics"
              :key="topic"
              class="min-h-20 rounded-lg border border-cyan-100/15 bg-slate-950/78 p-4 text-left font-black transition hover:border-cyan-300/40 hover:bg-cyan-300/10"
              type="button"
              @click="askTopic(topic)"
            >
              {{ topic }}
            </button>
          </div>
        </div>

        <div id="capital-flow">
          <SectionHeader eyebrow="Capital Flow" title="資金流向" />
          <div class="space-y-3 rounded-lg border border-cyan-100/15 bg-slate-950/78 p-5">
            <div v-for="flow in capitalFlows" :key="flow.label">
              <div class="mb-2 flex justify-between text-sm font-bold text-slate-300">
                <span>{{ flow.label }}</span>
                <span>{{ flow.value }}</span>
              </div>
              <div class="h-3 overflow-hidden rounded-full bg-slate-800">
                <div class="h-full rounded-full" :class="flow.barClass" :style="{ width: `${flow.width}%` }"></div>
              </div>
            </div>
          </div>
        </div>
        </section>
        </div>
      </div>
    </div>
  </main>
</template>

<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import AppSidebar from '../components/AppSidebar.vue'
import SectionHeader from '../components/home/SectionHeader.vue'

const props = defineProps({
  sectorName: {
    type: String,
    default: '',
  },
})

const router = useRouter()
const selectedSectorName = ref('')
const sectors = ref([
  { name: '半導體', change: 1.8, volume: '+18%', hotStocks: ['2330', '2454'], note: '晶圓代工、IC 設計與先進封裝同步受資金關注，短線觀察台積電與聯發科帶動性。' },
  { name: 'AI 伺服器', change: 2.4, volume: '+31%', hotStocks: ['2382', '6669'], note: '伺服器、散熱、電源與機殼供應鏈維持高討論度，量能是否延續是關鍵。' },
  { name: '電子零組件', change: 1.1, volume: '+12%', hotStocks: ['2308', '2327'], note: '被動元件與連接器受惠高速傳輸需求，留意族群輪動速度。' },
  { name: '金融', change: -0.2, volume: '-4%', hotStocks: ['2881', '2882'], note: '金融股偏防禦，資金在高息與壽險題材間切換。' },
])
const rankings = ref({})
const topics = ref(['AI 伺服器', '先進封裝', '高股息 ETF', '散熱模組', '機器人', '電力設備'])

const activeSector = computed(() => sectors.value.find((sector) => sector.name === selectedSectorName.value) || sectors.value[0])
const rankedSectors = computed(() => [...sectors.value].sort((a, b) => b.change - a.change))
const allStocks = computed(() => Object.values(rankings.value).flat())
const componentStocks = computed(() => {
  const symbols = activeSector.value?.hotStocks || []
  const stocks = symbols.map((symbol) => allStocks.value.find((stock) => stock.symbol === symbol)).filter(Boolean)
  if (stocks.length) return stocks
  return symbols.map((symbol) => ({
    symbol,
    name: '成分股',
    price: '-',
    change: formatPercent(activeSector.value.change),
    reason: '此股為類股代表股，適合搭配量價與法人動向追蹤。',
  }))
})
const relatedTopics = computed(() => {
  const base = [activeSector.value?.name, ...(topics.value || [])].filter(Boolean)
  return [...new Set(base)].slice(0, 6)
})
const capitalFlows = computed(() => {
  const change = activeSector.value?.change || 0
  return [
    { label: '短線成交熱度', value: activeSector.value?.volume || '-', width: clamp(52 + change * 10), barClass: 'bg-cyan-300' },
    { label: '主題擴散力', value: change >= 0 ? '升溫' : '降溫', width: clamp(58 + change * 8), barClass: change >= 0 ? 'bg-red-300' : 'bg-emerald-300' },
    { label: '輪動風險', value: change > 1.5 ? '偏高' : '中性', width: clamp(38 + Math.abs(change) * 12), barClass: 'bg-amber-300' },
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
    sectors.value = Array.isArray(data.sectors) && data.sectors.length ? data.sectors : sectors.value
    rankings.value = data.rankings ?? rankings.value
    topics.value = Array.isArray(data.topics) ? data.topics : topics.value
    const decoded = props.sectorName ? decodeURIComponent(props.sectorName) : ''
    selectedSectorName.value = sectors.value.find((sector) => sector.name === decoded)?.name || selectedSectorName.value || sectors.value[0]?.name
  } catch (error) {
    console.error('Failed to load sector data:', error)
    selectedSectorName.value = selectedSectorName.value || sectors.value[0]?.name
  }
}

function selectSector(name) {
  selectedSectorName.value = name
  router.replace({ name: 'sector-topic', params: { sectorName: name } })
}

function askSector() {
  router.push({ name: 'chat', query: { q: `請解讀 ${activeSector.value.name} 類股，包含排行、成分股、題材與資金流向。` } })
}

function askTopic(topic) {
  router.push({ name: 'chat', query: { q: `請分析 ${topic} 題材目前的市場熱度與相關股票。` } })
}

function formatPercent(value) {
  const number = Number(value) || 0
  return `${number >= 0 ? '+' : ''}${number.toFixed(1)}%`
}

function clamp(value) {
  return Math.min(Math.max(value, 12), 100)
}
</script>
