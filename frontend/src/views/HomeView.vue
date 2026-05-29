<template>
  <main class="home-page">
    <header class="topbar">
      <RouterLink class="brand" to="/">
        <span class="brand-mark">AI</span>
        <span>台股智能站</span>
      </RouterLink>
      <nav class="nav-links" aria-label="主要導覽">
        <a href="#market">大盤</a>
        <a href="#sectors">類股</a>
        <a href="#rankings">排行</a>
        <a href="#topics">主題</a>
      </nav>
    </header>

    <section class="hero-section">
      <div class="hero-copy">
        <p class="eyebrow">今日市場雷達</p>
        <h1>開盤、資金、題材與風險，一次問 AI。</h1>
        <p class="hero-text">
          輸入股票代號、名稱，或直接問自然語言問題，系統會帶你進入 AI 對話並建立分析脈絡。
        </p>
      </div>

      <form class="search-panel" @submit.prevent="goToChat(searchText)">
        <label for="market-search">主搜尋</label>
        <div class="search-box">
          <input
            id="market-search"
            v-model.trim="searchText"
            type="search"
            placeholder="輸入 2330、台積電，或「最近 AI 類股還能追嗎？」"
          />
          <button type="submit">問 AI</button>
        </div>
        <div class="quick-prompts">
          <button
            v-for="prompt in quickPrompts"
            :key="prompt"
            type="button"
            @click="goToChat(prompt)"
          >
            {{ prompt }}
          </button>
        </div>
      </form>
    </section>

    <section id="market" class="market-band">
      <div class="section-heading">
        <p class="eyebrow">Market Brief</p>
        <h2>今天市場發生什麼事</h2>
      </div>
      <p class="ai-summary">{{ marketSummary }}</p>
      <div class="market-grid">
        <article v-for="item in marketStats" :key="item.label" class="metric-card">
          <span>{{ item.label }}</span>
          <strong>{{ item.value }}</strong>
          <em :class="item.changeClass">{{ item.change }}</em>
        </article>
      </div>
    </section>

    <section id="sectors" class="content-section">
      <div class="section-heading">
        <p class="eyebrow">Sector Flow</p>
        <h2>類股行情</h2>
      </div>
      <div class="sector-grid">
        <article v-for="sector in sectors" :key="sector.name" class="sector-card">
          <div class="sector-top">
            <h3>{{ sector.name }}</h3>
            <strong :class="sector.change >= 0 ? 'up' : 'down'">
              {{ formatPercent(sector.change) }}
            </strong>
          </div>
          <p>{{ sector.note }}</p>
          <div class="sector-meta">
            <span>量能 {{ sector.volume }}</span>
            <span>{{ sector.hotStocks.join(' / ') }}</span>
          </div>
        </article>
      </div>
    </section>

    <section id="rankings" class="content-section rankings-section">
      <div class="section-heading">
        <p class="eyebrow">Stock Radar</p>
        <h2>台股排行</h2>
      </div>
      <div class="tabs" role="tablist" aria-label="台股排行分類">
        <button
          v-for="tab in rankingTabs"
          :key="tab.key"
          type="button"
          :class="{ active: selectedTab === tab.key }"
          @click="selectedTab = tab.key"
        >
          {{ tab.label }}
        </button>
      </div>
      <div class="stock-table" role="table" aria-label="排行清單">
        <div class="table-row table-head" role="row">
          <span>股票</span>
          <span>價格</span>
          <span>漲跌</span>
          <span>亮點</span>
          <span>操作</span>
        </div>
        <div v-for="stock in activeRanking" :key="stock.symbol" class="table-row" role="row">
          <span class="stock-name">
            <strong>{{ stock.symbol }}</strong>
            {{ stock.name }}
          </span>
          <span>{{ stock.price }}</span>
          <span :class="stock.change.startsWith('-') ? 'down' : 'up'">{{ stock.change }}</span>
          <span>{{ stock.reason }}</span>
          <span class="actions">
            <button type="button" @click="askStock(stock)">問 AI</button>
            <button type="button">自選</button>
            <button type="button">分析</button>
          </span>
        </div>
      </div>
    </section>

    <section id="topics" class="topic-band">
      <div class="section-heading">
        <p class="eyebrow">Hot Themes</p>
        <h2>近期熱門話題</h2>
      </div>
      <div class="topic-grid">
        <button v-for="topic in topics" :key="topic" type="button" @click="askTopic(topic)">
          {{ topic }}
        </button>
      </div>
    </section>
  </main>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'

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
  { label: '櫃買指數', value: '256.87', change: '+0.31%', changeClass: 'up' },
  { label: '成交量', value: '4,186 億', change: '+8.4%', changeClass: 'up' },
  { label: '漲跌家數', value: '612 / 447', change: '偏多', changeClass: 'up' },
  { label: '外資買賣超', value: '+86 億', change: '連 2 買', changeClass: 'up' },
  { label: '台指期', value: '22,156', change: '-18 點', changeClass: 'down' },
  { label: '美元 / 台幣', value: '31.42', change: '+0.05', changeClass: 'down' },
])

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
  { key: 'foreign', label: '外資買超排行' },
  { key: 'trust', label: '投信買超排行' },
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
    { symbol: '2308', name: '台達電', price: '386', change: '+2.2%', reason: '外資回補電源題材' },
    { symbol: '2382', name: '廣達', price: '291', change: '+1.8%', reason: 'AI 伺服器持續買超' },
    { symbol: '2330', name: '台積電', price: '986', change: '+0.7%', reason: '大型權值股配置' },
  ],
  trust: [
    { symbol: '3034', name: '聯詠', price: '528', change: '+1.5%', reason: '投信偏好高息電子' },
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
    sectors.value = Array.isArray(data.sectors) ? data.sectors : sectors.value
    rankingTabs.value = Array.isArray(data.rankingTabs) ? data.rankingTabs : rankingTabs.value
    rankings.value = data.rankings ?? rankings.value
    topics.value = Array.isArray(data.topics) ? data.topics : topics.value
  } catch (error) {
    console.error('Failed to load home market data:', error)
  }
}

function formatPercent(value) {
  return `${value >= 0 ? '+' : ''}${value.toFixed(1)}%`
}

function goToChat(text) {
  const query = text || '請幫我整理今天台股市場重點'
  router.push({ name: 'chat', query: { q: query } })
}

function askStock(stock) {
  goToChat(`請幫我分析 ${stock.symbol} ${stock.name} 的行情、新聞、財報與技術面`)
}

function askTopic(topic) {
  goToChat(`請幫我分析近期 ${topic} 類股的投資機會與風險`)
}
</script>
