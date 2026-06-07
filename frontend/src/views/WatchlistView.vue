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
              <p class="m-0 text-xs font-black uppercase tracking-[.18em] text-cyan-700">Sidebar 頁面</p>
              <h1 class="m-0 mt-2 text-4xl font-black text-slate-950 max-sm:text-3xl">Watchlist 自選股</h1>
              <p class="m-0 mt-3 max-w-4xl text-base leading-7 text-slate-600">
                這頁是獨立追蹤工作台，負責呈現自選股、提醒與 AI 追蹤摘要；詳細個股再從這裡進入 `Stock Detail`。
              </p>
            </div>

            <div class="flex flex-wrap gap-2">
              <button
                class="h-10 rounded-lg border border-slate-300 bg-white px-4 text-sm font-black text-slate-700 transition hover:border-cyan-400 hover:bg-cyan-50"
                type="button"
                @click="openPalette"
              >
                新增股票
              </button>
              <button
                class="h-10 rounded-lg bg-slate-950 px-4 text-sm font-black text-white transition hover:bg-cyan-700"
                type="button"
                @click="goToChat('請檢查我的自選股與分組狀態，整理今日異常、風險與下一步觀察重點。')"
              >
                AI 追蹤摘要
              </button>
            </div>
          </header>

          <section id="watchlist-summary" class="grid grid-cols-[minmax(0,1fr)_minmax(320px,.78fr)] gap-4 max-xl:grid-cols-1">
            <article class="rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
              <p class="m-0 text-xs font-black uppercase tracking-[.16em] text-cyan-700">頁內區塊</p>
              <h2 class="m-0 mt-2 text-2xl font-black text-slate-950">追蹤總覽</h2>
              <div class="mt-5 grid grid-cols-4 gap-3 max-lg:grid-cols-2 max-sm:grid-cols-1">
                <article v-for="item in summaryCards" :key="item.label" class="rounded-lg border border-slate-200 bg-slate-50 p-4">
                  <span class="text-sm font-bold text-slate-500">{{ item.label }}</span>
                  <strong class="mt-2 block text-2xl font-black text-slate-950">{{ item.value }}</strong>
                  <span class="mt-2 block text-sm font-semibold text-slate-500">{{ item.note }}</span>
                </article>
              </div>
            </article>

            <article id="ai-review" class="rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
              <p class="m-0 text-xs font-black uppercase tracking-[.16em] text-cyan-700">AI Review</p>
              <h2 class="m-0 mt-2 text-2xl font-black text-slate-950">今日 AI 追蹤重點</h2>
              <div class="mt-4 grid gap-3">
                <article v-for="note in aiNotes" :key="note.title" class="rounded-lg border border-slate-200 bg-slate-50 p-4">
                  <strong class="block text-base font-black text-slate-950">{{ note.title }}</strong>
                  <p class="m-0 mt-2 text-sm leading-6 text-slate-600">{{ note.body }}</p>
                </article>
              </div>
            </article>
          </section>

          <section id="focus-stocks" class="rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
            <div class="flex flex-wrap items-end justify-between gap-3">
              <div>
                <p class="m-0 text-xs font-black uppercase tracking-[.16em] text-cyan-700">頁內區塊</p>
                <h2 class="m-0 mt-2 text-2xl font-black text-slate-950">焦點清單</h2>
              </div>
              <p class="m-0 text-sm font-semibold text-slate-500">這些卡片是預覽，點進去才會進入上下文頁 `Stock Detail`。</p>
            </div>

            <div class="mt-4 grid gap-3">
              <button
                v-for="stock in focusStocks"
                :key="stock.symbol"
                class="grid min-h-16 grid-cols-[1fr_auto_auto] items-center gap-4 rounded-lg border border-slate-200 bg-slate-50 px-4 py-3 text-left transition hover:border-cyan-400 hover:bg-cyan-50 max-md:grid-cols-1"
                type="button"
                @click="viewStock(stock.symbol)"
              >
                <span>
                  <strong class="block text-lg text-slate-950">{{ stock.symbol }} {{ stock.name }}</strong>
                  <span class="text-sm text-slate-500">{{ stock.reason }}</span>
                </span>
                <strong class="font-black tabular-nums text-slate-950">{{ stock.price }}</strong>
                <span class="font-black tabular-nums" :class="stock.change.startsWith('-') ? 'text-emerald-600' : 'text-rose-600'">{{ stock.change }}</span>
              </button>
            </div>
          </section>

          <section id="alerts" class="grid grid-cols-2 gap-4 max-lg:grid-cols-1">
            <article class="rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
              <p class="m-0 text-xs font-black uppercase tracking-[.16em] text-cyan-700">Alerts</p>
              <h2 class="m-0 mt-2 text-2xl font-black text-slate-950">提醒清單</h2>
              <div class="mt-4 grid gap-3">
                <article v-for="alert in alerts" :key="alert.title" class="rounded-lg border border-slate-200 bg-slate-50 p-4">
                  <div class="flex items-start justify-between gap-3">
                    <strong class="text-slate-950">{{ alert.title }}</strong>
                    <span class="rounded-md border px-2 py-1 text-xs font-black" :class="alert.tone === 'warn' ? 'border-amber-200 bg-amber-50 text-amber-800' : 'border-cyan-200 bg-cyan-50 text-cyan-800'">
                      {{ alert.label }}
                    </span>
                  </div>
                  <p class="m-0 mt-2 text-sm leading-6 text-slate-600">{{ alert.body }}</p>
                </article>
              </div>
            </article>

            <article class="rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
              <p class="m-0 text-xs font-black uppercase tracking-[.16em] text-cyan-700">Page Rules</p>
              <h2 class="m-0 mt-2 text-2xl font-black text-slate-950">架構說明</h2>
              <div class="mt-4 grid gap-3">
                <div class="rounded-lg border border-slate-200 bg-slate-50 p-4">
                  <strong class="block text-slate-950">Sidebar 頁面</strong>
                  <p class="m-0 mt-2 text-sm leading-6 text-slate-600">`/watchlist` 是獨立頁面，所以能出現在左側主導覽。</p>
                </div>
                <div class="rounded-lg border border-slate-200 bg-slate-50 p-4">
                  <strong class="block text-slate-950">上下文頁面</strong>
                  <p class="m-0 mt-2 text-sm leading-6 text-slate-600">股票詳情不放 sidebar，而是從這裡的股票列或搜尋進入。</p>
                </div>
                <div class="rounded-lg border border-slate-200 bg-slate-50 p-4">
                  <strong class="block text-slate-950">頁內區塊</strong>
                  <p class="m-0 mt-2 text-sm leading-6 text-slate-600">`#watchlist-summary`、`#focus-stocks`、`#alerts`、`#ai-review` 只屬於本頁，不應出現在全站導覽。</p>
                </div>
              </div>
            </article>
          </section>
          </div>
        </div>
      </section>
    </div>
  </main>
</template>

<script setup>
import { useRouter } from 'vue-router'
import AppSidebar from '../components/AppSidebar.vue'
import DashboardHeader from '../components/DashboardHeader.vue'
import { buildChatRouteLocation } from '../features/ai-chat/mappers/chatContextMapper'

const router = useRouter()

const summaryCards = [
  { label: '追蹤股票', value: '12 檔', note: '分成長期、波段與題材觀察' },
  { label: '今日異常', value: '3 檔', note: '量價或新聞出現明顯變化' },
  { label: '強勢延續', value: '4 檔', note: '維持在短均線與量能上方' },
  { label: '風險提醒', value: '2 檔', note: '接近壓力區或題材過熱' },
]

const focusStocks = [
  { symbol: '2330', name: '台積電', price: '986', change: '+0.7%', reason: '權值股換手，仍是大盤核心觀察標的。' },
  { symbol: '2382', name: '廣達', price: '291', change: '+1.8%', reason: 'AI 伺服器題材延續，量能仍在。' },
  { symbol: '3017', name: '奇鋐', price: '688', change: '+6.7%', reason: '散熱族群維持強勢，但追價風險升高。' },
  { symbol: '2881', name: '富邦金', price: '78.1', change: '-1.6%', reason: '金融股整理，適合放進防守型監控。' },
]

const aiNotes = [
  { title: '資金仍集中在 AI 供應鏈', body: '你的追蹤清單裡，AI 伺服器與散熱相關股票占比偏高，短線表現亮眼，但產業集中度也同步升高。' },
  { title: '防守型標的正在回測支撐', body: '金融與高股息方向暫時缺乏明顯催化，但可作為波動降低時的資金停泊區。' },
  { title: '建議補一檔非電子觀察標的', body: '若要平衡輪動風險，可以加入航運、重電或內需型股票作為對照。' },
]

const alerts = [
  { title: '奇鋐接近前高壓力', label: '風險', tone: 'warn', body: '短線漲幅已大，若量縮再創高失敗，容易出現高檔震盪。' },
  { title: '台積電維持多方結構', label: '追蹤', tone: 'info', body: '仍是大盤方向錨點，若失守短均線，整體電子權值氣氛可能轉弱。' },
  { title: '廣達題材延續中', label: '追蹤', tone: 'info', body: '觀察訂單題材是否延伸到供應鏈，避免只剩龍頭撐盤。' },
]

function openPalette() {
  window.dispatchEvent(new CustomEvent('open-stock-command-palette'))
}

function viewStock(symbol) {
  router.push({ name: 'stock-detail', params: { symbol } })
}

function goToChat(query) {
  router.push(buildChatRouteLocation({
    question: query,
    pageType: 'watchlist',
    entityType: 'watchlist',
    entityId: 'default-watchlist',
    sourceView: 'WatchlistView',
  }))
}
</script>
