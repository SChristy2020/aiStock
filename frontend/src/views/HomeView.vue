<template>
  <main class="min-h-screen bg-[#f4f7fb] text-slate-950">
    <div class="grid min-h-screen grid-cols-[300px_minmax(0,1fr)] max-xl:grid-cols-1">
      <aside class="sticky top-0 h-screen border-r border-slate-200 bg-slate-950 text-white max-xl:relative max-xl:h-auto max-xl:border-b max-xl:border-r-0">
        <div class="flex h-full min-h-0 flex-col p-5 max-xl:h-auto">
          <RouterLink class="inline-flex items-center gap-3 text-white no-underline" to="/">
            <span class="grid size-10 place-items-center rounded-lg border border-cyan-300/30 bg-cyan-300/12 text-sm font-black text-cyan-200">AI</span>
            <span>
              <strong class="block text-lg font-black">AI 台股助理</strong>
              <span class="text-xs font-bold uppercase tracking-[.16em] text-slate-500">Market OS</span>
            </span>
          </RouterLink>

          <nav class="mt-7 grid flex-1 content-start gap-5 overflow-y-auto pr-1 [scrollbar-width:thin] max-xl:grid-cols-2 max-xl:overflow-visible max-xl:pr-0 max-md:grid-cols-1" aria-label="網站導覽">
            <section v-for="section in sidebarSections" :key="section.title" class="grid gap-2">
              <p class="m-0 text-[11px] font-black uppercase tracking-[.18em] text-cyan-200/80">{{ section.title }}</p>
              <div class="grid gap-1">
                <button
                  v-for="item in section.items"
                  :key="item.label"
                  class="flex min-h-10 w-full items-center justify-between gap-3 rounded-lg border border-transparent px-3 py-2 text-left text-sm font-bold text-slate-300 transition hover:border-cyan-300/25 hover:bg-white/6 hover:text-white"
                  type="button"
                  @click="handleSidebarItem(item)"
                >
                  <span>{{ item.label }}</span>
                  <span v-if="item.badge" class="rounded-md border border-cyan-300/25 bg-cyan-300/10 px-1.5 py-0.5 text-[10px] font-black text-cyan-100">{{ item.badge }}</span>
                </button>
              </div>
            </section>
          </nav>

          <div class="mt-5 rounded-lg border border-white/10 bg-white/6 p-4">
            <p class="m-0 text-xs font-black uppercase tracking-[.16em] text-cyan-200">SESSION</p>
            <h2 class="m-0 mt-2 text-xl font-black">盤中工作台</h2>
            <p class="m-0 mt-3 text-sm font-black text-slate-100">AI 盤中摘要</p>
            <p class="m-0 mt-2 text-sm leading-6 text-slate-400">今天市場偏弱，電子與金融分歧。AI 已整理 3 個觀察重點。</p>
            <div class="mt-4 grid grid-cols-2 gap-2">
              <button
                class="h-10 rounded-lg border border-cyan-300/35 bg-cyan-300/10 text-sm font-black text-cyan-50 transition hover:bg-cyan-300/20"
                type="button"
                @click="showIntradaySummary()"
              >
                查看摘要
              </button>
              <button
                class="h-10 rounded-lg bg-cyan-300 text-sm font-black text-slate-950 transition hover:bg-cyan-200"
                type="button"
                @click="goToChat()"
              >
                AI 問盤
              </button>
            </div>
          </div>
        </div>
      </aside>

      <section class="min-w-0">
        <header class="sticky top-0 z-30 border-b border-slate-200 bg-white/90 backdrop-blur">
          <div class="mx-auto grid w-[min(1500px,calc(100%_-_32px))] grid-cols-[minmax(260px,1fr)_auto] items-center gap-4 py-3 max-lg:grid-cols-1">
            <form class="relative" @submit.prevent="goToChat(searchText)">
              <label class="sr-only" for="dashboard-search">輸入股票、題材或盤勢問題</label>
              <input
                id="dashboard-search"
                v-model.trim="searchText"
                class="h-12 w-full rounded-lg border border-slate-300 bg-white px-4 pr-28 text-sm font-semibold text-slate-950 outline-none transition placeholder:text-slate-400 focus:border-cyan-500 focus:ring-4 focus:ring-cyan-100"
                placeholder="輸入 2330、AI 伺服器、外資買超，或直接問 AI..."
                type="search"
              />
              <button class="absolute right-2 top-2 h-8 rounded-md bg-slate-950 px-3 text-sm font-black text-white transition hover:bg-cyan-700" type="submit">
                問 AI
              </button>
            </form>

            <div class="flex flex-wrap items-center justify-end gap-2 max-lg:justify-start">
              <RouterLink class="inline-flex h-10 items-center rounded-lg border border-slate-300 bg-white px-3 text-sm font-black text-slate-800 no-underline transition hover:border-slate-400 hover:bg-slate-50" to="/stocks/2330">
                台積電詳情
              </RouterLink>
              <RouterLink class="inline-flex h-10 items-center rounded-lg border border-slate-300 bg-white px-3 text-sm font-black text-slate-800 no-underline transition hover:border-slate-400 hover:bg-slate-50" to="/sectors">
                題材排行
              </RouterLink>
            </div>
          </div>
        </header>

        <div class="mx-auto w-[min(1500px,calc(100%_-_32px))] py-5">
          <section id="dashboard" class="grid grid-cols-[minmax(0,1fr)_310px] items-start gap-4 max-lg:grid-cols-1">
            <div>
              <p class="m-0 text-xs font-black uppercase tracking-[.18em] text-cyan-700">Dashboard</p>
              <h1 class="m-0 mt-2 text-4xl font-black tracking-normal text-slate-950 max-sm:text-3xl">台股即時儀表板</h1>
              <p class="m-0 mt-3 max-w-4xl text-base leading-7 text-slate-600">{{ marketSummary }}</p>
            </div>
            <div class="rounded-lg border border-slate-200 bg-white p-4 shadow-sm">
              <span class="block text-xs font-black uppercase tracking-[.16em] text-slate-400">更新時間</span>
              <strong class="mt-2 block text-lg font-black text-slate-950">{{ formattedUpdatedAt }}</strong>
              <span class="mt-2 block text-sm font-semibold text-slate-500">{{ dataSourceLabel }}</span>
            </div>
          </section>

          <section id="market" class="mt-5 grid grid-cols-6 gap-3 max-2xl:grid-cols-3 max-md:grid-cols-2 max-sm:grid-cols-1">
            <article
              v-for="item in dashboardStats"
              :key="item.label"
              class="min-h-32 rounded-lg border border-slate-200 bg-white p-4 shadow-sm"
            >
              <span class="text-sm font-bold text-slate-500">{{ item.label }}</span>
              <strong class="mt-3 block text-2xl font-black tabular-nums text-slate-950">{{ item.value }}</strong>
              <span
                class="mt-3 inline-flex rounded-md border px-2 py-1 text-xs font-black tabular-nums"
                :class="item.changeClass === 'down' || String(item.change).startsWith('-') ? 'border-emerald-200 bg-emerald-50 text-emerald-700' : 'border-rose-200 bg-rose-50 text-rose-700'"
              >
                {{ item.change }}
              </span>
            </article>
          </section>

          <section id="indices" class="mt-5 grid grid-cols-[minmax(0,1.15fr)_minmax(360px,.85fr)] gap-4 max-xl:grid-cols-1">
            <div class="grid content-start gap-4">
              <TaiexTrendChart :chart="mainIndexChart" size="large" />
              <TaiexTrendChart v-if="tpexIndexChart" :chart="tpexIndexChart" size="compact" />
            </div>

            <div class="grid content-start gap-4">
              <TaiexTrendChart
                v-for="chart in rightIndexCharts"
                :key="chart.key || chart.title"
                :chart="chart"
                size="compact"
              />
            </div>
          </section>

          <section class="mt-5 grid grid-cols-[minmax(0,1.05fr)_minmax(280px,.72fr)_minmax(280px,.72fr)] items-stretch gap-4 max-2xl:grid-cols-[minmax(0,1fr)_minmax(320px,.8fr)] max-lg:grid-cols-1">
            <article class="rounded-lg border border-slate-200 bg-white p-5 shadow-sm max-2xl:col-span-2 max-lg:col-span-1">
              <div class="flex items-start justify-between gap-3">
                <div>
                  <p class="m-0 text-xs font-black uppercase tracking-[.16em] text-cyan-700">Market Pulse</p>
                  <h2 class="m-0 mt-2 text-2xl font-black">盤勢判讀</h2>
                </div>
                <span
                  class="rounded-md border px-2 py-1 text-xs font-black"
                  :class="isIndexDown ? 'border-emerald-200 bg-emerald-50 text-emerald-700' : 'border-rose-200 bg-rose-50 text-rose-700'"
                >
                  {{ indexTone }}
                </span>
              </div>

              <div class="mt-5 grid grid-cols-3 gap-4 max-xl:grid-cols-1">
                <div v-for="signal in briefSignals" :key="signal.label" class="border-l border-slate-100 pl-4 first:border-l-0 first:pl-0 max-xl:border-l-0 max-xl:border-t max-xl:pl-0 max-xl:pt-3 max-xl:first:border-t-0 max-xl:first:pt-0">
                  <span class="text-sm font-bold text-slate-500">{{ signal.label }}</span>
                  <strong class="mt-1 block text-lg font-black text-slate-950">{{ signal.value }}</strong>
                  <p class="m-0 mt-1 text-sm leading-6 text-slate-600">{{ signal.note }}</p>
                </div>
              </div>
            </article>

            <article class="rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
              <p class="m-0 text-xs font-black uppercase tracking-[.16em] text-cyan-700">Breadth</p>
              <h2 class="m-0 mt-2 text-2xl font-black">漲跌家數</h2>
              <div class="mt-4 grid gap-4">
                <div v-for="item in breadthItems" :key="item.label">
                  <div class="mb-2 flex items-center justify-between gap-3 text-sm">
                    <span class="font-bold text-slate-600">{{ item.label }}</span>
                    <strong class="tabular-nums text-slate-950">{{ item.value }}</strong>
                  </div>
                  <div class="h-2 overflow-hidden rounded-full bg-slate-100">
                    <div
                      class="h-full rounded-full"
                      :class="item.kind === 'down' ? 'bg-emerald-500' : item.kind === 'flat' ? 'bg-amber-400' : 'bg-rose-500'"
                      :style="{ width: `${item.width}%` }"
                    ></div>
                  </div>
                </div>
              </div>
            </article>

            <article class="rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
              <p class="m-0 text-xs font-black uppercase tracking-[.16em] text-cyan-700">Quick Ask</p>
              <div class="mt-4 grid gap-2">
                <button
                  v-for="prompt in quickPrompts"
                  :key="prompt"
                  class="min-h-11 rounded-lg border border-slate-200 bg-slate-50 px-3 py-2 text-left text-sm font-bold leading-6 text-slate-700 transition hover:border-cyan-300 hover:bg-cyan-50 hover:text-slate-950"
                  type="button"
                  @click="goToChat(prompt)"
                >
                  {{ prompt }}
                </button>
              </div>
            </article>
          </section>

          <section id="sectors" class="mt-7">
            <div class="mb-3 flex items-end justify-between gap-4 max-sm:block">
              <div>
                <p class="m-0 text-xs font-black uppercase tracking-[.16em] text-cyan-700">Sector Heatmap</p>
                <h2 class="m-0 mt-2 text-2xl font-black">類股熱區</h2>
              </div>
              <RouterLink class="text-sm font-black text-cyan-700 no-underline hover:text-cyan-900" to="/sectors">查看完整題材排行</RouterLink>
            </div>

            <div class="grid grid-cols-[repeat(auto-fit,minmax(178px,1fr))] gap-3">
              <button
                v-for="sector in topSectors"
                :key="sector.name"
                class="min-h-44 rounded-lg border bg-white p-4 text-left shadow-sm transition hover:-translate-y-0.5 hover:shadow-md"
                :class="Number(sector.change) < 0 ? 'border-emerald-200 hover:border-emerald-300' : 'border-rose-200 hover:border-rose-300'"
                type="button"
                @click="goToSector(sector)"
              >
                <div class="flex items-start justify-between gap-3">
                  <strong class="text-lg font-black text-slate-950">{{ sector.name }}</strong>
                  <span
                    class="rounded-md border px-2 py-1 text-sm font-black tabular-nums"
                    :class="Number(sector.change) < 0 ? 'border-emerald-200 bg-emerald-50 text-emerald-700' : 'border-rose-200 bg-rose-50 text-rose-700'"
                  >
                    {{ formatPercent(sector.change) }}
                  </span>
                </div>
                <p class="m-0 mt-3 line-clamp-2 text-sm leading-6 text-slate-600">{{ sector.note }}</p>
                <div class="mt-4 flex flex-wrap gap-2">
                  <span
                    v-for="symbol in sector.hotStocks"
                    :key="symbol"
                    class="rounded-md border border-slate-200 bg-slate-50 px-2 py-1 text-xs font-black text-slate-600"
                  >
                    {{ symbol }}
                  </span>
                </div>
                <span class="mt-4 block text-sm font-bold text-slate-500">量能 {{ sector.volume }}</span>
              </button>
            </div>
          </section>

          <section id="rankings" class="mt-7 grid grid-cols-[minmax(0,1fr)_360px] gap-4 max-xl:grid-cols-1">
            <div>
              <div class="mb-3 flex items-end justify-between gap-4 max-md:block">
                <div>
                  <p class="m-0 text-xs font-black uppercase tracking-[.16em] text-cyan-700">Stock Radar</p>
                  <h2 class="m-0 mt-2 text-2xl font-black">股票雷達</h2>
                </div>
                <div class="flex gap-2 overflow-x-auto pb-1 max-md:mt-3" role="tablist" aria-label="排行榜類型">
                  <button
                    v-for="tab in rankingTabs"
                    :key="tab.key"
                    class="h-9 flex-none rounded-lg border px-3 text-sm font-black transition"
                    :class="selectedTab === tab.key ? 'border-slate-950 bg-slate-950 text-white' : 'border-slate-300 bg-white text-slate-600 hover:border-cyan-400 hover:text-slate-950'"
                    type="button"
                    @click="selectedTab = tab.key"
                  >
                    {{ tab.label }}
                  </button>
                </div>
              </div>

              <div class="overflow-hidden rounded-lg border border-slate-200 bg-white shadow-sm">
                <div class="overflow-x-auto max-md:hidden">
                  <div class="min-w-[860px]" role="table" :aria-label="activeTabLabel">
                    <div class="grid min-h-11 grid-cols-[1fr_.55fr_.55fr_1.35fr_1fr] items-center gap-4 border-b border-slate-200 bg-slate-50 px-4 text-xs font-black uppercase tracking-[.08em] text-slate-500" role="row">
                      <span>股票</span>
                      <span class="text-right">價格</span>
                      <span class="text-right">漲跌</span>
                      <span>觸發原因</span>
                      <span class="text-right">動作</span>
                    </div>
                    <div class="max-h-[480px] overflow-y-auto [scrollbar-width:thin]">
                      <div
                        v-for="stock in rankingPreview"
                        :key="`${selectedTab}-${stock.symbol}`"
                        class="grid min-h-16 grid-cols-[1fr_.55fr_.55fr_1.35fr_1fr] items-center gap-4 border-b border-slate-100 px-4 py-3 last:border-b-0 hover:bg-slate-50"
                        role="row"
                      >
                        <span>
                          <strong class="block text-lg font-black text-slate-950">{{ stock.symbol }}</strong>
                          <span class="text-sm font-semibold text-slate-500">{{ stock.name }}</span>
                        </span>
                        <span class="text-right font-bold tabular-nums text-slate-800">{{ stock.price }}</span>
                        <span class="text-right font-black tabular-nums" :class="String(stock.change).startsWith('-') ? 'text-emerald-600' : 'text-rose-600'">{{ stock.change }}</span>
                        <span class="text-sm leading-6 text-slate-600">{{ stock.reason }}</span>
                        <span class="flex justify-end gap-2">
                          <button class="h-9 rounded-md border border-slate-300 bg-white px-3 text-sm font-black text-slate-700 transition hover:border-cyan-400 hover:bg-cyan-50" type="button" @click="askStock(stock)">
                            問 AI
                          </button>
                          <button class="h-9 rounded-md bg-slate-950 px-3 text-sm font-black text-white transition hover:bg-cyan-700" type="button" @click="viewStock(stock)">
                            詳情
                          </button>
                        </span>
                      </div>
                      <div v-if="rankingPreview.length === 0" class="px-4 py-10 text-center font-bold text-slate-500">
                        目前沒有可顯示的股票資料
                      </div>
                    </div>
                  </div>
                </div>

                <div class="hidden gap-3 p-3 max-md:grid">
                  <article
                    v-for="stock in rankingPreview"
                    :key="`mobile-${selectedTab}-${stock.symbol}`"
                    class="rounded-lg border border-slate-200 bg-slate-50 p-4"
                  >
                    <div class="flex items-start justify-between gap-3">
                      <span>
                        <strong class="block text-xl font-black text-slate-950">{{ stock.symbol }}</strong>
                        <span class="text-sm font-semibold text-slate-500">{{ stock.name }}</span>
                      </span>
                      <span class="text-right">
                        <strong class="block font-black tabular-nums text-slate-950">{{ stock.price }}</strong>
                        <span class="mt-1 block font-black tabular-nums" :class="String(stock.change).startsWith('-') ? 'text-emerald-600' : 'text-rose-600'">{{ stock.change }}</span>
                      </span>
                    </div>
                    <p class="m-0 mt-3 text-sm leading-6 text-slate-600">{{ stock.reason }}</p>
                    <div class="mt-4 grid grid-cols-2 gap-2">
                      <button class="h-10 rounded-md border border-slate-300 bg-white text-sm font-black text-slate-700 transition hover:border-cyan-400 hover:bg-cyan-50" type="button" @click="askStock(stock)">
                        問 AI
                      </button>
                      <button class="h-10 rounded-md bg-slate-950 text-sm font-black text-white transition hover:bg-cyan-700" type="button" @click="viewStock(stock)">
                        詳情
                      </button>
                    </div>
                  </article>
                  <div v-if="rankingPreview.length === 0" class="px-4 py-10 text-center font-bold text-slate-500">
                    目前沒有可顯示的股票資料
                  </div>
                </div>
              </div>
            </div>

            <aside class="grid content-start gap-4">
              <article id="watchlist" class="rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
                <p class="m-0 text-xs font-black uppercase tracking-[.16em] text-cyan-700">Watchlist</p>
                <h2 class="m-0 mt-2 text-2xl font-black">焦點清單</h2>
                <div class="mt-4 grid gap-2">
                  <button
                    v-for="stock in focusStocks"
                    :key="`focus-${stock.symbol}`"
                    class="grid min-h-14 grid-cols-[1fr_auto] items-center gap-3 rounded-lg border border-slate-200 bg-slate-50 px-3 py-2 text-left transition hover:border-cyan-300 hover:bg-cyan-50"
                    type="button"
                    @click="viewStock(stock)"
                  >
                    <span>
                      <strong class="block text-slate-950">{{ stock.symbol }} {{ stock.name }}</strong>
                      <span class="text-xs font-semibold text-slate-500">{{ stock.reason }}</span>
                    </span>
                    <span class="font-black tabular-nums" :class="String(stock.change).startsWith('-') ? 'text-emerald-600' : 'text-rose-600'">{{ stock.change }}</span>
                  </button>
                </div>
              </article>

              <article id="topics" class="rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
                <p class="m-0 text-xs font-black uppercase tracking-[.16em] text-cyan-700">Theme Monitor</p>
                <h2 class="m-0 mt-2 text-2xl font-black">題材監控</h2>
                <div class="mt-4 flex flex-wrap gap-2">
                  <button
                    v-for="topic in topTopics"
                    :key="topic"
                    class="min-h-9 rounded-lg border border-slate-200 bg-white px-3 text-sm font-black text-slate-700 transition hover:border-cyan-400 hover:bg-cyan-50 hover:text-slate-950"
                    type="button"
                    @click="askTopic(topic)"
                  >
                    {{ topic }}
                  </button>
                </div>
              </article>
            </aside>
          </section>
        </div>
      </section>
    </div>
  </main>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import TaiexTrendChart from '../components/home/TaiexTrendChart.vue'

const router = useRouter()
const searchText = ref('')
const selectedTab = ref('gainers')
const updatedAt = ref(new Date())
const dataSource = ref('本地預設資料')

const sidebarSections = [
  {
    title: '總覽',
    items: [
      { label: '總覽儀表板', hash: '#dashboard' },
    ],
  },
  {
    title: '市場觀察',
    items: [
      { label: '大盤行情', hash: '#market' },
      { label: '股票詳情', to: { name: 'stock-detail', params: { symbol: '2330' } } },
      { label: '類股 / 題材', to: { name: 'sector-topic' } },
      { label: '股票雷達', hash: '#rankings', tab: 'aiHeat' },
      { label: '漲跌排行', hash: '#rankings', tab: 'gainers' },
      { label: '法人籌碼', hash: '#rankings', tab: 'foreign' },
      { label: '新聞摘要', hash: '#topics' },
    ],
  },
  {
    title: 'AI 助理',
    items: [
      { label: 'AI 問盤', chatPrompt: '請幫我整理今天台股市場重點', badge: 'AI' },
      { label: '風險檢查', chatPrompt: '請幫我檢查目前自選股與市場盤勢的主要風險' },
      { label: 'AI 每日摘要', chatPrompt: '請產生今天台股每日摘要，包含大盤、類股、個股與風險提醒' },
      { label: '對話紀錄', to: { name: 'chat', query: { view: 'history' } } },
    ],
  },
  {
    title: '我的追蹤',
    items: [
      { label: '自選股', hash: '#watchlist' },
      { label: '偏好設定', chatPrompt: '我想設定我的投資偏好，請引導我選擇風險承受度、投資風格與偏好產業' },
    ],
  },
]

const quickPrompts = [
  '請整理今天台股市場重點',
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

const indexCharts = ref([
  { ...taiexChart.value, key: 'taiex' },
  {
    key: 'tpex',
    title: '上櫃指數',
    current: '431.07',
    change: '-9.03',
    changePercent: '-2.05%',
    previousClose: 440.1,
    tradeValue: 'TPEx',
    points: [
      { time: '06/01', value: 446.02, volume: 0 },
      { time: '06/02', value: 440.64, volume: 0 },
      { time: '06/03', value: 446.82, volume: 0 },
      { time: '06/04', value: 440.1, volume: 0 },
      { time: '06/05', value: 431.07, volume: 0 },
    ],
  },
  {
    key: 'electronics',
    title: '電子類股指數',
    current: '2,917.66',
    change: '-44.91',
    changePercent: '-1.52%',
    previousClose: 2962.57,
    tradeValue: 'TWSE',
    points: [
      { time: '09:00', value: 2917.66, volume: 0 },
      { time: '10:00', value: 2917.66, volume: 0 },
      { time: '11:00', value: 2917.66, volume: 0 },
      { time: '12:00', value: 2917.66, volume: 0 },
      { time: '13:00', value: 2917.66, volume: 0 },
    ],
  },
  {
    key: 'finance',
    title: '金融保險指數',
    current: '2,930.55',
    change: '+23.03',
    changePercent: '+0.79%',
    previousClose: 2907.52,
    tradeValue: 'TWSE',
    points: [
      { time: '09:00', value: 2930.55, volume: 0 },
      { time: '10:00', value: 2930.55, volume: 0 },
      { time: '11:00', value: 2930.55, volume: 0 },
      { time: '12:00', value: 2930.55, volume: 0 },
      { time: '13:00', value: 2930.55, volume: 0 },
    ],
  },
  {
    key: 'semiconductor',
    title: '半導體指數',
    current: '1,521.49',
    change: '-19.69',
    changePercent: '-1.28%',
    previousClose: 1541.18,
    tradeValue: 'TWSE',
    points: [
      { time: '09:00', value: 1521.49, volume: 0 },
      { time: '10:00', value: 1521.49, volume: 0 },
      { time: '11:00', value: 1521.49, volume: 0 },
      { time: '12:00', value: 1521.49, volume: 0 },
      { time: '13:00', value: 1521.49, volume: 0 },
    ],
  },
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

const dashboardStats = computed(() => marketStats.value.slice(0, 6))
const mainIndexChart = computed(() => indexCharts.value.find((chart) => chart.key === 'taiex') ?? taiexChart.value)
const tpexIndexChart = computed(() => indexCharts.value.find((chart) => chart.key === 'tpex') ?? null)
const rightIndexCharts = computed(() => {
  const preferredOrder = ['finance', 'electronics', 'semiconductor']
  const preferredCharts = preferredOrder
    .map((key) => indexCharts.value.find((chart) => chart.key === key))
    .filter(Boolean)
  if (preferredCharts.length) return preferredCharts
  return indexCharts.value.filter((chart) => !['taiex', 'tpex'].includes(chart.key)).slice(0, 3)
})
const activeRanking = computed(() => rankings.value[selectedTab.value] ?? [])
const rankingPreview = computed(() => activeRanking.value.slice(0, 10))
const activeTabLabel = computed(() => rankingTabs.value.find((tab) => tab.key === selectedTab.value)?.label ?? '股票排行')
const topSectors = computed(() => [...sectors.value].sort((a, b) => Number(b.change) - Number(a.change)).slice(0, 9))
const leadingSector = computed(() => topSectors.value[0] ?? null)
const laggingSector = computed(() => [...sectors.value].sort((a, b) => Number(a.change) - Number(b.change))[0] ?? null)
const focusStocks = computed(() => {
  const source = rankings.value.aiHeat?.length ? rankings.value.aiHeat : activeRanking.value
  return source.slice(0, 5)
})
const topTopics = computed(() => topics.value.slice(0, 8))
const isIndexDown = computed(() => String(taiexChart.value.change ?? '').startsWith('-'))
const indexTone = computed(() => (isIndexDown.value ? '偏弱整理' : '偏多輪動'))
const dataSourceLabel = computed(() => {
  if (typeof dataSource.value === 'string') return dataSource.value
  return dataSource.value?.name || 'TWSE + Yahoo Finance'
})
const formattedUpdatedAt = computed(() => {
  return new Intl.DateTimeFormat('zh-TW', {
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    hour12: false,
  }).format(updatedAt.value)
})
const breadthItems = computed(() => {
  const items = [
    { label: '上漲家數', kind: 'up', stat: findMarketStat(['上漲']) },
    { label: '下跌家數', kind: 'down', stat: findMarketStat(['下跌']) },
    { label: '平盤家數', kind: 'flat', stat: findMarketStat(['平盤']) },
  ]
  const total = items.reduce((sum, item) => sum + parseDisplayNumber(item.stat?.value), 0) || 1
  return items.map((item) => {
    const value = item.stat?.value ?? '-'
    const count = parseDisplayNumber(value)
    return {
      label: item.label,
      kind: item.kind,
      value,
      width: Math.max((count / total) * 100, count ? 8 : 0),
    }
  })
})
const briefSignals = computed(() => [
  {
    label: '領漲族群',
    value: leadingSector.value ? `${leadingSector.value.name} ${formatPercent(leadingSector.value.change)}` : '-',
    note: leadingSector.value?.note || '等待類股資料更新。',
  },
  {
    label: '弱勢觀察',
    value: laggingSector.value ? `${laggingSector.value.name} ${formatPercent(laggingSector.value.change)}` : '-',
    note: laggingSector.value?.note || '等待類股資料更新。',
  },
  {
    label: '雷達清單',
    value: `${activeTabLabel.value} ${activeRanking.value.length} 檔`,
    note: '切換排行可以快速查看不同資金與題材條件下的股票清單。',
  },
])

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
    indexCharts.value = normalizeIndexCharts(data.indexCharts, taiexChart.value)
    if (shouldUseRemoteSectors(data.sectors)) {
      sectors.value = data.sectors
    }
    rankingTabs.value = Array.isArray(data.rankingTabs) ? data.rankingTabs : rankingTabs.value
    if (hasRankingRows(data.rankings)) {
      rankings.value = data.rankings
    }
    if (Array.isArray(data.topics) && data.topics.length >= 5) {
      topics.value = data.topics
    }
    dataSource.value = data.source ?? 'TWSE + Yahoo Finance'
    updatedAt.value = new Date()
  } catch (error) {
    console.error('Failed to load home market data:', error)
    dataSource.value = '本地預設資料'
  }
}

function goToChat(text) {
  const query = text || '請幫我整理今天台股市場重點'
  router.push({ name: 'chat', query: { q: query } })
}

function handleSidebarItem(item) {
  if (item.tab) {
    selectedTab.value = item.tab
  }

  if (item.to) {
    router.push(item.to)
    return
  }

  if (item.chatPrompt) {
    goToChat(item.chatPrompt)
    return
  }

  if (item.hash) {
    scrollToSection(item.hash)
  }
}

function scrollToSection(hash) {
  const target = document.querySelector(hash)
  if (!target) return
  target.scrollIntoView({ behavior: 'smooth', block: 'start' })
  window.history.replaceState(null, '', hash)
}

function showIntradaySummary() {
  goToChat('請整理今天台股盤中摘要，列出 3 個觀察重點、強弱類股與風險提醒')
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

function formatPercent(value) {
  const number = Number(value) || 0
  return `${number >= 0 ? '+' : ''}${number.toFixed(1)}%`
}

function shouldUseRemoteSectors(value) {
  if (!Array.isArray(value) || value.length === 0) return false
  return value.length > 2 || value.some((sector) => Number(sector.change) !== 0)
}

function hasRankingRows(value) {
  if (!value || typeof value !== 'object') return false
  return Object.values(value).some((rows) => Array.isArray(rows) && rows.length > 0)
}

function normalizeIndexCharts(value, fallbackChart) {
  if (Array.isArray(value) && value.length) {
    return value
  }
  return [{ ...fallbackChart, key: 'taiex' }]
}

function findMarketStat(tokens) {
  return marketStats.value.find((item) => tokens.some((token) => item.label.includes(token)))
}

function parseDisplayNumber(value) {
  const number = Number(String(value ?? '').replace(/[^\d.-]/g, ''))
  return Number.isFinite(number) ? number : 0
}
</script>
