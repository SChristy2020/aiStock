<template>
  <main class="watchlist-page min-h-screen">
    <div class="min-h-screen">
      <AppSidebar />

      <section class="min-w-0 xl:ml-[300px]">
        <DashboardHeader />
        <div class="px-4 pb-14 pt-5 xl:px-8">
          <div class="mx-auto grid w-full max-w-[1440px] gap-5">
            <header class="watchlist-hero overflow-hidden rounded-lg border p-6 shadow-sm">
              <div class="flex flex-wrap items-start justify-between gap-4">
                <div class="max-w-4xl">
                  <p class="watchlist-kicker m-0 text-xs font-black uppercase tracking-[.18em]">Watchlist Workspace</p>
                  <h1 class="m-0 mt-3 text-4xl font-black max-sm:text-3xl">Watchlist 自選股</h1>
                  <p class="watchlist-hero-copy m-0 mt-3 text-base leading-7">
                    用研究工作台方式整理觀察名單、分類與警示，先看組合狀態，再快速切進個股與 AI 追蹤。
                  </p>
                </div>

                <div class="flex flex-wrap gap-2">
                  <button class="watchlist-btn watchlist-btn-secondary h-10 rounded-lg px-4 text-sm font-black" type="button" @click="openPalette">
                    新增股票
                  </button>
                  <button
                    class="watchlist-btn watchlist-btn-primary h-10 rounded-lg px-4 text-sm font-black"
                    type="button"
                    @click="goToChat('請依照我的追蹤清單與分類，整理今日值得優先追蹤的股票、風險與後續觀察重點。')"
                  >
                    AI 生成摘要
                  </button>
                </div>
              </div>
            </header>

            <section id="watchlist-summary" class="grid grid-cols-[minmax(0,1fr)_minmax(340px,.92fr)] gap-4 max-xl:grid-cols-1">
              <article class="watchlist-panel rounded-lg border p-5 shadow-sm">
                <p class="watchlist-kicker m-0 text-xs font-black uppercase tracking-[.16em]">Portfolio Monitor</p>
                <h2 class="m-0 mt-2 text-2xl font-black">追蹤總覽</h2>
                <div class="mt-5 grid grid-cols-4 gap-3 max-lg:grid-cols-2 max-sm:grid-cols-1">
                  <article v-for="item in summaryCards" :key="item.label" class="watchlist-stat rounded-lg border p-4">
                    <span class="watchlist-text-soft text-sm font-bold">{{ item.label }}</span>
                    <strong class="mt-2 block text-2xl font-black">{{ item.value }}</strong>
                    <span class="watchlist-text-soft mt-2 block text-sm font-semibold">{{ item.note }}</span>
                  </article>
                </div>
              </article>

              <article class="watchlist-panel watchlist-panel-emphasis rounded-lg border p-5 shadow-sm">
                <p class="watchlist-kicker m-0 text-xs font-black uppercase tracking-[.16em]">Desk Signal</p>
                <h2 class="m-0 mt-2 text-2xl font-black">追蹤節奏</h2>
                <div class="mt-5 grid gap-3">
                  <article v-for="signal in deskSignals" :key="signal.title" class="watchlist-signal rounded-lg border p-4">
                    <div class="flex items-center justify-between gap-3">
                      <strong class="text-base font-black">{{ signal.title }}</strong>
                      <span class="watchlist-metric rounded-md border px-2 py-1 text-xs font-black">
                        {{ signal.metric }}
                      </span>
                    </div>
                    <p class="watchlist-text-soft m-0 mt-2 text-sm leading-6">{{ signal.body }}</p>
                  </article>
                </div>
              </article>
            </section>

            <section class="watchlist-panel rounded-lg border p-5 shadow-sm">
              <div class="flex flex-wrap items-start justify-between gap-4">
                <div>
                  <p class="watchlist-kicker m-0 text-xs font-black uppercase tracking-[.16em]">Tracking List</p>
                  <h2 class="m-0 mt-2 text-2xl font-black">追蹤清單</h2>
                  <p class="watchlist-text-soft m-0 mt-2 text-sm leading-6">
                    先用分類切出研究脈絡，再從清單裡看價格、訊號、觸發條件與下一步觀察。
                  </p>
                </div>

                <form class="flex flex-wrap items-center gap-2" @submit.prevent="createCategory">
                  <input
                    v-model.trim="newCategoryName"
                    class="watchlist-input h-10 min-w-[220px] rounded-lg px-3 text-sm outline-none ring-0"
                    type="text"
                    placeholder="建立新的分類，例如：高殖利率"
                  />
                  <button class="watchlist-btn watchlist-btn-primary h-10 rounded-lg px-4 text-sm font-black" type="submit">
                    建立分類
                  </button>
                </form>
              </div>

              <div class="mt-5 flex flex-wrap gap-2">
                <button
                  v-for="category in categories"
                  :key="category"
                  class="watchlist-chip rounded-lg border px-3 py-2 text-sm font-black"
                  :class="activeCategory === category ? 'watchlist-chip-active' : 'watchlist-chip-idle'"
                  type="button"
                  @click="activeCategory = category"
                >
                  {{ category }}
                </button>
              </div>

              <div class="mt-5 overflow-hidden rounded-lg border watchlist-table-shell">
                <div class="watchlist-table-head watchlist-table-grid gap-3 border-b px-4 py-3 text-xs font-black uppercase tracking-[.14em] max-xl:hidden">
                  <span>分類 / 股票</span>
                  <span>研究假設</span>
                  <span>現價</span>
                  <span>漲跌</span>
                  <span>觀察訊號</span>
                  <span>觸發條件</span>
                  <span class="text-right">操作</span>
                </div>

                <div class="watchlist-table-body grid divide-y">
                  <article
                    v-for="stock in filteredStocks"
                    :key="`${stock.category}-${stock.symbol}`"
                    class="watchlist-table-row watchlist-table-grid items-center gap-3 px-4 py-4 max-xl:grid-cols-1"
                  >
                    <div class="min-w-0">
                      <span class="watchlist-tag inline-flex rounded-md border px-2 py-1 text-xs font-black">
                        {{ stock.category }}
                      </span>
                      <strong class="mt-3 block text-base font-black">{{ stock.symbol }} {{ stock.name }}</strong>
                    </div>

                    <p class="watchlist-text-body m-0 min-w-0 text-sm leading-6">{{ stock.thesis }}</p>
                    <strong class="min-w-0 text-base font-black tabular-nums">{{ stock.price }}</strong>
                    <span class="min-w-0 text-base font-black tabular-nums" :class="stock.change.startsWith('-') ? 'watchlist-down' : 'watchlist-up'">
                      {{ stock.change }}
                    </span>
                    <p class="watchlist-text-body m-0 min-w-0 text-sm leading-6">{{ stock.signal }}</p>
                    <p class="watchlist-text-soft m-0 min-w-0 text-sm leading-6">{{ stock.trigger }}</p>

                    <div class="min-w-0 flex flex-wrap justify-end gap-2 max-xl:justify-start">
                      <button
                        class="watchlist-btn watchlist-btn-secondary h-9 rounded-lg px-3 text-sm font-black"
                        type="button"
                        @click="goToChat(`請分析 ${stock.symbol} ${stock.name}，並結合我在 ${stock.category} 分類中的觀察邏輯，整理風險與進出場觀察。`)"
                      >
                        問 AI
                      </button>
                      <button class="watchlist-btn watchlist-btn-primary h-9 rounded-lg px-3 text-sm font-black" type="button" @click="viewStock(stock.symbol)">
                        查看個股
                      </button>
                    </div>
                  </article>
                </div>
              </div>

              <p v-if="!filteredStocks.length" class="watchlist-empty m-0 mt-4 rounded-lg border border-dashed px-4 py-6 text-sm font-semibold">
                目前這個分類還沒有股票，先建立觀察名單，之後就能把標的放進來。
              </p>
            </section>

            <section class="grid grid-cols-[minmax(0,1fr)_minmax(320px,.78fr)] gap-4 max-xl:grid-cols-1">
              <article class="watchlist-panel rounded-lg border p-5 shadow-sm">
                <p class="watchlist-kicker m-0 text-xs font-black uppercase tracking-[.16em]">Watchlist Alerts</p>
                <h2 class="m-0 mt-2 text-2xl font-black">提醒與觀察</h2>
                <div class="mt-4 grid gap-3">
                  <article v-for="alert in alerts" :key="alert.title" class="watchlist-note rounded-lg border p-4">
                    <div class="flex items-start justify-between gap-3">
                      <strong>{{ alert.title }}</strong>
                      <span class="rounded-md border px-2 py-1 text-xs font-black" :class="alert.tone === 'warn' ? 'watchlist-pill-warn' : 'watchlist-pill-info'">
                        {{ alert.label }}
                      </span>
                    </div>
                    <p class="watchlist-text-body m-0 mt-2 text-sm leading-6">{{ alert.body }}</p>
                  </article>
                </div>
              </article>

              <article class="watchlist-panel rounded-lg border p-5 shadow-sm">
                <p class="watchlist-kicker m-0 text-xs font-black uppercase tracking-[.16em]">Category Notes</p>
                <h2 class="m-0 mt-2 text-2xl font-black">分類備註</h2>
                <div class="mt-4 grid gap-3">
                  <article v-for="note in categoryNotes" :key="note.title" class="watchlist-note-muted rounded-lg border p-4">
                    <strong class="block text-base font-black">{{ note.title }}</strong>
                    <p class="watchlist-text-body m-0 mt-2 text-sm leading-6">{{ note.body }}</p>
                  </article>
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
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import AppSidebar from '../components/AppSidebar.vue'
import DashboardHeader from '../components/DashboardHeader.vue'
import { useAIContextStore } from '../features/ai-chat/composables/useAIContextStore'
import { mergeWatchlistStocks } from '../lib/watchlistStorage'

const router = useRouter()
const aiContextStore = useAIContextStore()

const deskSignals = [
  { title: 'AI 伺服器鏈仍是主軸', metric: '動能偏強', body: '核心標的仍維持強勢結構，但短線漲幅擴大，追蹤重點轉向量縮守穩與法人續買。' },
  { title: '高股息與金融股偏防守', metric: '資金輪動', body: '市場風格出現分流，若電子指標股轉弱，資金可能回流至殖利率與低波動族群。' },
  { title: '分類研究比單點追價更重要', metric: '紀律優先', body: '先看類別邏輯是否成立，再確認個股是否達到你設定的價格區間與催化條件。' },
]

const seededStocks = [
  { category: 'AI 核心', symbol: '2330', name: '台積電', price: '986', change: '+1.2%', signal: '站回 5 日線', trigger: '量能續增且外資連 2 買', thesis: '先進製程與 AI 晶片需求延續，觀察法說前資金是否持續提前卡位。' },
  { category: 'AI 核心', symbol: '2382', name: '廣達', price: '291', change: '+2.4%', signal: '伺服器接單強', trigger: '突破前高 295', thesis: 'AI 伺服器出貨節奏未變，重點看法人是否同步上修全年預估。' },
  { category: '高殖利率', symbol: '2882', name: '國泰金', price: '63.8', change: '-0.6%', signal: '回測月線', trigger: '守住 62.5 並出現止跌量縮', thesis: '金融族群作為防守配置，留意配息題材是否重新吸引長線資金。' },
  { category: '高殖利率', symbol: '2891', name: '中信金', price: '41.2', change: '+0.8%', signal: '區間整理', trigger: '殖利率題材重新放量', thesis: '存股資金穩定，但短線需等市場風格由高波動成長股切回低波動標的。' },
  { category: '景氣循環', symbol: '2002', name: '中鋼', price: '25.7', change: '+0.4%', signal: '跌深反彈', trigger: '站穩季線', thesis: '原物料報價若回穩，鋼鐵族群有機會從低檔修復，但持續性仍需驗證。' },
  { category: '景氣循環', symbol: '2603', name: '長榮', price: '214', change: '-1.1%', signal: '高檔震盪', trigger: '運價續漲且回測不破 210', thesis: '航運仍受報價與題材影響，先觀察是否從事件驅動轉為趨勢延續。' },
  { category: '觀察中', symbol: '3017', name: '奇鋐', price: '688', change: '+5.6%', signal: '創高後拉回', trigger: '回踩 670 不破', thesis: '散熱需求與 AI 題材強，但波動加大，適合列入等待區而非直接追價。' },
]

const alerts = [
  { title: 'AI 核心類股短線漲幅偏大', label: '留意追價', tone: 'warn', body: '若量縮但股價續漲，代表籌碼開始集中，後續容易放大波動。' },
  { title: '高殖利率分類適合做風格平衡', label: '配置建議', tone: 'info', body: '當成長股波動擴大時，這類標的可作為組合緩衝，降低追蹤名單整體震盪。' },
  { title: '觀察中分類建議設定更明確的條件', label: '紀律管理', tone: 'info', body: '把等待進場的標的寫清楚價格帶與事件條件，後續決策會更乾淨。' },
]

const categoryNotes = [
  { title: 'AI 核心', body: '適合放主流趨勢延續型標的，重點看營收動能、法人籌碼與短中期均線結構。' },
  { title: '高殖利率', body: '適合放防守與現金流邏輯較強的股票，評估殖利率時也要同步看獲利穩定度。' },
  { title: '觀察中', body: '用來放還沒達成進場條件的標的，讓研究與執行分開，避免情緒性追價。' },
]

const baseCategories = ['全部', 'AI 核心', '高殖利率', '景氣循環', '觀察中']
const categories = ref(baseCategories)
const watchlistStocks = ref([])
const activeCategory = ref('全部')
const newCategoryName = ref('')

const summaryCards = computed(() => [
  { label: '追蹤標的', value: `${watchlistStocks.value.length} 檔`, note: '整合預設清單與手動加入標的' },
  { label: '分類數量', value: `${Math.max(categories.value.length - 1, 0)} 組`, note: '研究邏輯已分層管理' },
  { label: '今日異動', value: `${Math.min(watchlistStocks.value.length, 5)} 檔`, note: '優先追蹤具條件觸發的標的' },
  { label: '風險提示', value: '2 則', note: '短線追價與財報前波動' },
])

const filteredStocks = computed(() => {
  if (activeCategory.value === '全部') return watchlistStocks.value
  return watchlistStocks.value.filter((stock) => stock.category === activeCategory.value)
})

onMounted(() => {
  syncWatchlistStocks()
  window.addEventListener('watchlist-updated', syncWatchlistStocks)
})

onBeforeUnmount(() => {
  window.removeEventListener('watchlist-updated', syncWatchlistStocks)
})

function createCategory() {
  if (!newCategoryName.value) return
  if (categories.value.includes(newCategoryName.value)) {
    activeCategory.value = newCategoryName.value
    newCategoryName.value = ''
    return
  }

  categories.value.push(newCategoryName.value)
  activeCategory.value = newCategoryName.value
  newCategoryName.value = ''
}

function syncWatchlistStocks() {
  watchlistStocks.value = mergeWatchlistStocks(seededStocks)
  const nextCategories = new Set(baseCategories)
  for (const stock of watchlistStocks.value) {
    if (stock.category) nextCategories.add(stock.category)
  }
  categories.value = [...nextCategories]
}

function openPalette() {
  window.dispatchEvent(new CustomEvent('open-stock-command-palette'))
}

function viewStock(symbol) {
  router.push({ name: 'stock-detail', params: { symbol } })
}

function goToChat(query) {
  aiContextStore.openAIChatWithContext(router, {
    question: query,
    pageType: 'watchlist',
    entityType: 'watchlist',
    entityId: 'default-watchlist',
    sourceView: 'WatchlistView',
    watchlistIds: ['default-watchlist'],
    selectedWatchlist: 'default-watchlist',
  })
}
</script>

<style scoped>
.watchlist-page {
  background:
    radial-gradient(circle at top left, rgba(56, 189, 248, 0.1), transparent 28%),
    radial-gradient(circle at top right, rgba(14, 165, 233, 0.08), transparent 24%),
    var(--app-bg);
  color: var(--app-text);
}

.watchlist-hero {
  border-color: color-mix(in srgb, var(--app-border) 92%, white 8%);
  color: var(--app-text);
  background:
    linear-gradient(135deg, color-mix(in srgb, var(--app-surface) 90%, white 10%) 0%, color-mix(in srgb, var(--app-surface-strong) 86%, white 14%) 100%);
}

.watchlist-hero-copy,
.watchlist-text-soft {
  color: var(--app-text-soft);
}

.watchlist-text-body {
  color: var(--app-text-muted);
}

.watchlist-kicker {
  color: #0891b2;
}

.watchlist-panel {
  border-color: var(--app-border);
  color: var(--app-text);
  background: color-mix(in srgb, var(--app-surface) 96%, transparent 4%);
}

.watchlist-panel-emphasis {
  border-color: color-mix(in srgb, var(--app-border) 80%, #0ea5e9 20%);
  color: var(--app-text);
  background:
    linear-gradient(180deg, color-mix(in srgb, var(--app-surface) 94%, #eaf6ff 6%) 0%, color-mix(in srgb, var(--app-surface-muted) 90%, #dbeafe 10%) 100%);
}

.watchlist-signal {
  border-color: var(--app-border);
  background: color-mix(in srgb, var(--app-surface) 92%, #f8fbff 8%);
}

.watchlist-metric {
  border-color: rgba(14, 165, 233, 0.25);
  color: #0f7490;
  background: rgba(14, 165, 233, 0.1);
}

.watchlist-stat,
.watchlist-note,
.watchlist-note-muted {
  border-color: var(--app-border);
}

.watchlist-stat,
.watchlist-note {
  background:
    linear-gradient(180deg, color-mix(in srgb, var(--app-surface) 92%, white 8%) 0%, color-mix(in srgb, var(--app-surface-muted) 96%, white 4%) 100%);
}

.watchlist-note-muted {
  background: var(--app-surface-muted);
}

.watchlist-input {
  border: 1px solid var(--app-border);
  color: var(--app-text);
  background: var(--app-surface-muted);
}

.watchlist-input::placeholder {
  color: var(--app-text-soft);
}

.watchlist-input:focus {
  border-color: rgba(14, 165, 233, 0.7);
  background: var(--app-surface);
}

.watchlist-btn {
  border: 1px solid transparent;
  transition:
    background-color 180ms ease,
    border-color 180ms ease,
    color 180ms ease,
    box-shadow 180ms ease;
}

.watchlist-btn-primary {
  border-color: rgba(8, 145, 178, 0.22);
  color: white;
  background: linear-gradient(135deg, #0f172a 0%, #0b2540 100%);
}

.watchlist-btn-primary:hover {
  background: linear-gradient(135deg, #155e75 0%, #0f3b5f 100%);
}

.watchlist-btn-secondary {
  border-color: var(--app-border-strong);
  color: var(--app-text-muted);
  background: color-mix(in srgb, var(--app-surface) 94%, white 6%);
}

.watchlist-btn-secondary:hover {
  border-color: rgba(14, 165, 233, 0.45);
  color: #0f7490;
  background: rgba(34, 211, 238, 0.08);
}

.watchlist-chip {
  transition:
    background-color 180ms ease,
    border-color 180ms ease,
    color 180ms ease;
}

.watchlist-chip-active {
  border-color: #0f172a;
  color: white;
  background: #0f172a;
}

.watchlist-chip-idle {
  border-color: var(--app-border);
  color: var(--app-text-muted);
  background: var(--app-surface-muted);
}

.watchlist-chip-idle:hover {
  border-color: rgba(14, 165, 233, 0.45);
  color: #0f7490;
  background: rgba(34, 211, 238, 0.08);
}

.watchlist-table-shell {
  border-color: var(--app-border);
  overflow-x: hidden;
}

.watchlist-table-head {
  border-color: var(--app-border);
  color: var(--app-text-soft);
  background: color-mix(in srgb, var(--app-surface-muted) 86%, var(--app-surface) 14%);
}

.watchlist-table-grid {
  display: grid;
  grid-template-columns: minmax(0, 140px) minmax(0, 1.1fr) minmax(72px, 0.55fr) minmax(72px, 0.55fr) minmax(0, 0.8fr) minmax(0, 1fr) minmax(132px, 0.72fr);
}

.watchlist-table-row {
  background: color-mix(in srgb, var(--app-surface) 98%, transparent 2%);
  transition:
    background-color 180ms ease,
    border-color 180ms ease,
    transform 180ms ease,
    box-shadow 180ms ease;
}

.watchlist-table-row:hover {
  background: color-mix(in srgb, var(--app-surface-strong) 80%, #dff8ff 20%);
  box-shadow:
    inset 3px 0 0 rgba(14, 165, 233, 0.78),
    inset 0 1px 0 rgba(255, 255, 255, 0.28);
  transform: translateX(1px);
}

.watchlist-table-shell .divide-y > :not([hidden]) ~ :not([hidden]) {
  border-color: var(--app-border);
}

.watchlist-table-body {
  max-height: 560px;
  overflow-y: auto;
  overflow-x: hidden;
  scrollbar-gutter: stable;
}

.watchlist-table-body::-webkit-scrollbar {
  width: 10px;
}

.watchlist-table-body::-webkit-scrollbar-track {
  background: color-mix(in srgb, var(--app-surface-muted) 88%, transparent 12%);
}

.watchlist-table-body::-webkit-scrollbar-thumb {
  border: 2px solid transparent;
  border-radius: 999px;
  background: linear-gradient(180deg, rgba(14, 165, 233, 0.5), rgba(15, 23, 42, 0.38));
  background-clip: padding-box;
}

.watchlist-table-body::-webkit-scrollbar-thumb:hover {
  background: linear-gradient(180deg, rgba(14, 165, 233, 0.72), rgba(15, 23, 42, 0.52));
  background-clip: padding-box;
}

.watchlist-tag {
  border-color: rgba(8, 145, 178, 0.18);
  color: #0f7490;
  background: rgba(34, 211, 238, 0.12);
}

.watchlist-up {
  color: #dc2626;
}

.watchlist-down {
  color: #059669;
}

.watchlist-empty {
  border-color: var(--app-border-strong);
  color: var(--app-text-soft);
  background: var(--app-surface-muted);
}

.watchlist-pill-warn {
  border-color: rgba(245, 158, 11, 0.35);
  color: #b45309;
  background: rgba(251, 191, 36, 0.12);
}

.watchlist-pill-info {
  border-color: rgba(14, 165, 233, 0.28);
  color: #0f7490;
  background: rgba(34, 211, 238, 0.12);
}

:global(:root[data-theme="dark"]) .watchlist-kicker {
  color: #7dd3fc;
}

:global(:root[data-theme="dark"]) .watchlist-hero {
  border-color: rgba(148, 163, 184, 0.18);
  background:
    linear-gradient(135deg, rgba(15, 23, 36, 0.92) 0%, rgba(20, 31, 47, 0.96) 100%);
}

:global(:root[data-theme="dark"]) .watchlist-panel-emphasis {
  border-color: color-mix(in srgb, var(--app-border) 65%, #0f2740 35%);
  color: #eff6ff;
  background:
    linear-gradient(180deg, rgba(15, 27, 45, 0.96) 0%, rgba(24, 38, 62, 0.96) 100%);
}

:global(:root[data-theme="dark"]) .watchlist-btn-secondary {
  color: #d6e3f1;
  background: rgba(255, 255, 255, 0.04);
}

:global(:root[data-theme="dark"]) .watchlist-btn-secondary:hover,
:global(:root[data-theme="dark"]) .watchlist-chip-idle:hover {
  color: #a5f3fc;
  background: rgba(34, 211, 238, 0.1);
}

:global(:root[data-theme="dark"]) .watchlist-chip-active {
  border-color: rgba(56, 189, 248, 0.45);
  background: rgba(8, 145, 178, 0.22);
}

:global(:root[data-theme="dark"]) .watchlist-tag {
  border-color: rgba(103, 232, 249, 0.2);
  color: #a5f3fc;
  background: rgba(34, 211, 238, 0.12);
}

:global(:root[data-theme="dark"]) .watchlist-table-row:hover {
  background: color-mix(in srgb, var(--app-surface-strong) 84%, rgba(8, 145, 178, 0.18) 16%);
  box-shadow:
    inset 3px 0 0 rgba(103, 232, 249, 0.8),
    inset 0 1px 0 rgba(148, 163, 184, 0.18);
}

:global(:root[data-theme="dark"]) .watchlist-table-body::-webkit-scrollbar-track {
  background: rgba(255, 255, 255, 0.04);
}

:global(:root[data-theme="dark"]) .watchlist-table-body::-webkit-scrollbar-thumb {
  background: linear-gradient(180deg, rgba(34, 211, 238, 0.48), rgba(148, 163, 184, 0.26));
  background-clip: padding-box;
}

:global(:root[data-theme="dark"]) .watchlist-signal {
  border-color: rgba(148, 163, 184, 0.16);
  background: rgba(255, 255, 255, 0.05);
}

:global(:root[data-theme="dark"]) .watchlist-metric {
  border-color: rgba(56, 189, 248, 0.3);
  color: #d9f7ff;
  background: rgba(56, 189, 248, 0.12);
}

:global(:root[data-theme="dark"]) .watchlist-pill-warn {
  color: #fcd34d;
  background: rgba(245, 158, 11, 0.16);
}

:global(:root[data-theme="dark"]) .watchlist-pill-info {
  color: #a5f3fc;
  background: rgba(34, 211, 238, 0.14);
}

@media (max-width: 1279px) {
  .watchlist-table-body {
    max-height: 720px;
  }

  .watchlist-table-grid {
    display: grid;
    grid-template-columns: 1fr;
  }

  .watchlist-table-row {
    gap: 10px;
    transform: none;
  }

  .watchlist-table-row:hover {
    transform: none;
  }
}
</style>
