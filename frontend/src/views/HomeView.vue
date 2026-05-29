<template>
  <main class="relative min-h-screen overflow-hidden bg-[linear-gradient(180deg,rgba(17,34,49,0.72)_0,rgba(15,42,57,0.76)_430px,rgba(12,24,35,0.94)_980px),radial-gradient(circle_at_18%_18%,rgba(103,232,249,0.22),transparent_34%),radial-gradient(circle_at_82%_4%,rgba(96,165,250,0.18),transparent_30%),linear-gradient(rgba(103,232,249,0.055)_1px,transparent_1px),linear-gradient(90deg,rgba(103,232,249,0.055)_1px,transparent_1px),url('https://images.unsplash.com/photo-1642790106117-e829e14a795f?auto=format&fit=crop&w=1800&q=80')] bg-[length:auto,auto,auto,48px_48px,48px_48px,cover] bg-fixed bg-top bg-no-repeat">
    <AppHeader />
    <HeroSearch v-model="searchText" :prompts="quickPrompts" @search="goToChat" />
    <MarketBrief :summary="marketSummary" :stats="marketStats" :chart="taiexChart" />
    <SectorFlow :sectors="sectors" @select-sector="goToSector" />
    <StockRadar
      :tabs="rankingTabs"
      :selected-tab="selectedTab"
      :stocks="activeRanking"
      @select-tab="selectedTab = $event"
      @ask-stock="askStock"
      @view-stock="viewStock"
    />
    <HotTopics :topics="topics" @ask-topic="askTopic" />
  </main>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import AppHeader from '../components/home/AppHeader.vue'
import HeroSearch from '../components/home/HeroSearch.vue'
import HotTopics from '../components/home/HotTopics.vue'
import MarketBrief from '../components/home/MarketBrief.vue'
import SectorFlow from '../components/home/SectorFlow.vue'
import StockRadar from '../components/home/StockRadar.vue'

const router = useRouter()
const searchText = ref('')
const selectedTab = ref('gainers')

const quickPrompts = [
  '台積電最近可以買嗎？',
  '最近 AI 類股還能追嗎？',
  '請整理今天外資買超重點',
]

const marketSummary = ref(
  '今日台股開高走低，電子權值股壓回，但 AI 伺服器、散熱與重電族群仍見資金輪動，短線盤面偏向題材選股。'
)

const marketStats = ref([
  { label: '加權指數', value: '22,184.12', change: '+0.42%', changeClass: 'up' },
  { label: '上市成交值', value: '4,186 億', change: '真實成交', changeClass: 'up' },
  { label: '上市成交量', value: '612 萬張', change: '真實成交', changeClass: 'up' },
  { label: '上漲家數', value: '612', change: '57.8%', changeClass: 'up' },
  { label: '下跌家數', value: '447', change: '42.2%', changeClass: 'down' },
  { label: '平盤家數', value: '78', change: '7.1%', changeClass: 'up' },
])

const taiexChart = ref({
  title: '加權指數',
  current: '22,184.12',
  change: '+0.00',
  changePercent: '+0.00%',
  previousClose: 22184.12,
  tradeValue: '-',
  points: [
    { time: '09:00', value: 22184.12, volume: 0 },
    { time: '10:00', value: 22184.12, volume: 0 },
    { time: '11:00', value: 22184.12, volume: 0 },
    { time: '12:00', value: 22184.12, volume: 0 },
    { time: '13:00', value: 22184.12, volume: 0 },
  ],
})

const sectors = ref([
  { name: '半導體', change: 0.8, volume: '+12%', hotStocks: ['2330', '3034'], note: '先進製程與設備鏈相對抗跌，權值股整理後仍是大盤關鍵。' },
  { name: '電子零組件', change: 1.3, volume: '+18%', hotStocks: ['2327', '2382'], note: 'PCB、連接器與機構件輪動，量能放大但需留意追價風險。' },
  { name: 'AI 伺服器', change: 2.1, volume: '+26%', hotStocks: ['6669', '3017'], note: '資金集中於散熱、PCB、機殼族群，短線動能偏強。' },
  { name: '金融', change: -0.2, volume: '-3%', hotStocks: ['2881', '2882'], note: '高股息與壽險股買盤降溫，表現偏向防守。' },
  { name: '航運', change: 0.6, volume: '+9%', hotStocks: ['2603', '2615'], note: '運價題材支撐反彈，波動仍受國際報價牽動。' },
  { name: '生技', change: -0.5, volume: '-7%', hotStocks: ['6446', '4147'], note: '族群缺乏主流資金，個股以題材與法說行情為主。' },
  { name: '觀光', change: 0.4, volume: '+5%', hotStocks: ['2727', '5706'], note: '暑假消費預期升溫，飯店與餐飲股緩步回流。' },
  { name: '營建', change: -0.8, volume: '+2%', hotStocks: ['2542', '2515'], note: '政策與利率變數仍壓抑評價，短線承接力較弱。' },
  { name: '綠能', change: 1.0, volume: '+14%', hotStocks: ['1609', '6443'], note: '電力設備與儲能題材延續，留意量縮後的支撐。' },
])

const rankingTabs = ref([
  { key: 'gainers', label: '今日漲幅排行' },
  { key: 'losers', label: '今日跌幅排行' },
  { key: 'volume', label: '成交量排行' },
  { key: 'foreign', label: '資金焦點' },
  { key: 'trust', label: '低基期轉強' },
  { key: 'aiHeat', label: 'AI 熱度排行' },
])

const rankings = ref({
  gainers: [
    { symbol: '3017', name: '奇鋐', price: '688', change: '+6.7%', reason: '散熱需求升溫' },
    { symbol: '6669', name: '緯穎', price: '2,420', change: '+5.4%', reason: 'AI 伺服器訂單題材' },
    { symbol: '3324', name: '雙鴻', price: '742', change: '+4.9%', reason: '高階散熱動能' },
  ],
  losers: [
    { symbol: '2603', name: '長榮', price: '174.5', change: '-3.2%', reason: '短線漲多拉回' },
    { symbol: '2881', name: '富邦金', price: '78.1', change: '-1.6%', reason: '金融股整理' },
    { symbol: '6446', name: '藥華藥', price: '612', change: '-1.2%', reason: '生技買盤轉弱' },
  ],
  volume: [
    { symbol: '2330', name: '台積電', price: '986', change: '+0.7%', reason: '權值股換手' },
    { symbol: '2317', name: '鴻海', price: '176', change: '+1.1%', reason: 'AI 伺服器量能' },
    { symbol: '3481', name: '群創', price: '14.2', change: '+0.4%', reason: '面板低價股活絡' },
  ],
  foreign: [
    { symbol: '2308', name: '台達電', price: '386', change: '+2.2%', reason: '高成交值且收紅' },
    { symbol: '2382', name: '廣達', price: '291', change: '+1.8%', reason: 'AI 伺服器成交值放大' },
    { symbol: '2330', name: '台積電', price: '986', change: '+0.7%', reason: '大型權值股配置' },
  ],
  trust: [
    { symbol: '3034', name: '聯詠', price: '528', change: '+1.5%', reason: '量價轉強' },
    { symbol: '2356', name: '英業達', price: '54.8', change: '+2.4%', reason: '伺服器題材延續' },
    { symbol: '1605', name: '華新', price: '36.7', change: '+1.0%', reason: '電力線材需求' },
  ],
  aiHeat: [
    { symbol: '2330', name: '台積電', price: '986', change: '+0.7%', reason: '供應鏈討論最高' },
    { symbol: '6669', name: '緯穎', price: '2,420', change: '+5.4%', reason: 'AI 訂單關注升溫' },
    { symbol: '3017', name: '奇鋐', price: '688', change: '+6.7%', reason: '散熱題材熱度高' },
  ],
})

const topics = ref([
  'AI 伺服器',
  '台積電供應鏈',
  '散熱族群',
  '高股息 ETF',
  '機器人概念股',
  '電力 / 重電',
  '半導體設備',
])

const activeRanking = computed(() => rankings.value[selectedTab.value] ?? [])

onMounted(() => {
  fetchHomeData()
})

async function fetchHomeData() {
  try {
    const response = await fetch('/api/home')
    if (!response.ok) {
      throw new Error(`Home API failed with ${response.status}`)
    }
    const data = await response.json()
    marketSummary.value = data.marketSummary ?? marketSummary.value
    marketStats.value = Array.isArray(data.marketStats) ? data.marketStats : marketStats.value
    taiexChart.value = data.taiexChart ?? taiexChart.value
    sectors.value = Array.isArray(data.sectors) ? data.sectors : sectors.value
    rankingTabs.value = Array.isArray(data.rankingTabs) ? data.rankingTabs : rankingTabs.value
    rankings.value = data.rankings ?? rankings.value
    topics.value = Array.isArray(data.topics) ? data.topics : topics.value
  } catch (error) {
    console.error('Failed to load home market data:', error)
  }
}

function goToChat(text) {
  const query = text || '請幫我整理今天台股市場重點'
  router.push({ name: 'chat', query: { q: query } })
}

function askStock(stock) {
  goToChat(`請幫我分析 ${stock.symbol} ${stock.name} 的行情、新聞、財報與技術面`)
}

function viewStock(stock) {
  router.push({ name: 'stock-detail', params: { symbol: stock.symbol } })
}

function askTopic(topic) {
  goToChat(`請幫我分析近期 ${topic} 類股的投資機會與風險`)
}
function goToSector(sector) {
  router.push({ name: 'sector-topic', params: { sectorName: sector.name } })
}
</script>
