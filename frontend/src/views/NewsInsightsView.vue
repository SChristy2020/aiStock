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
              <h1 class="m-0 mt-2 text-4xl font-black text-slate-950 max-sm:text-3xl">News / Insights 新聞與觀察</h1>
              <p class="m-0 mt-3 max-w-4xl text-base leading-7 text-slate-600">
                這頁不是單純新聞列表，而是把市場、個股、類股事件整理成可追蹤的觀察入口，再交給 AI 做影響分析。
              </p>
            </div>

            <button
              class="h-10 rounded-lg bg-slate-950 px-4 text-sm font-black text-white transition hover:bg-cyan-700"
              type="button"
              @click="goToChat('請整理今天市場新聞，並標示可能影響的股票、類股與風險。')"
            >
              AI 新聞摘要
            </button>
          </header>

          <section id="market-news" class="rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
            <div class="flex flex-wrap items-end justify-between gap-3">
              <div>
                <p class="m-0 text-xs font-black uppercase tracking-[.16em] text-cyan-700">頁內區塊</p>
                <h2 class="m-0 mt-2 text-2xl font-black text-slate-950">市場新聞</h2>
              </div>
              <span class="text-sm font-semibold text-slate-500">聚焦大盤、資金方向與政策事件</span>
            </div>
            <div class="mt-4 grid gap-3">
              <article v-for="item in marketNews" :key="item.title" class="rounded-lg border border-slate-200 bg-slate-50 p-4">
                <div class="flex flex-wrap gap-2 text-xs font-black text-slate-500">
                  <span>{{ item.source }}</span>
                  <span>{{ item.time }}</span>
                </div>
                <h3 class="m-0 mt-2 text-lg font-black text-slate-950">{{ item.title }}</h3>
                <p class="m-0 mt-2 text-sm leading-6 text-slate-600">{{ item.summary }}</p>
              </article>
            </div>
          </section>

          <section class="grid grid-cols-2 gap-4 max-lg:grid-cols-1">
            <article id="stock-news" class="rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
              <p class="m-0 text-xs font-black uppercase tracking-[.16em] text-cyan-700">頁內區塊</p>
              <h2 class="m-0 mt-2 text-2xl font-black text-slate-950">個股新聞</h2>
              <div class="mt-4 grid gap-3">
                <button
                  v-for="item in stockNews"
                  :key="item.title"
                  class="rounded-lg border border-slate-200 bg-slate-50 p-4 text-left transition hover:border-cyan-400 hover:bg-cyan-50"
                  type="button"
                  @click="viewStock(item.symbol)"
                >
                  <strong class="block text-slate-950">{{ item.symbol }} {{ item.name }}</strong>
                  <h3 class="m-0 mt-2 text-base font-black text-slate-950">{{ item.title }}</h3>
                  <p class="m-0 mt-2 text-sm leading-6 text-slate-600">{{ item.summary }}</p>
                </button>
              </div>
            </article>

            <article id="sector-news" class="rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
              <p class="m-0 text-xs font-black uppercase tracking-[.16em] text-cyan-700">頁內區塊</p>
              <h2 class="m-0 mt-2 text-2xl font-black text-slate-950">類股新聞</h2>
              <div class="mt-4 grid gap-3">
                <button
                  v-for="item in sectorNews"
                  :key="item.title"
                  class="rounded-lg border border-slate-200 bg-slate-50 p-4 text-left transition hover:border-cyan-400 hover:bg-cyan-50"
                  type="button"
                  @click="goToSector(item.sector)"
                >
                  <strong class="block text-slate-950">{{ item.sector }}</strong>
                  <h3 class="m-0 mt-2 text-base font-black text-slate-950">{{ item.title }}</h3>
                  <p class="m-0 mt-2 text-sm leading-6 text-slate-600">{{ item.summary }}</p>
                </button>
              </div>
            </article>
          </section>

          <section id="ai-summary" class="rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
            <p class="m-0 text-xs font-black uppercase tracking-[.16em] text-cyan-700">AI Summary</p>
            <h2 class="m-0 mt-2 text-2xl font-black text-slate-950">AI 影響分析</h2>
            <div class="mt-4 grid grid-cols-3 gap-3 max-lg:grid-cols-1">
              <article v-for="card in aiCards" :key="card.title" class="rounded-lg border border-slate-200 bg-slate-50 p-4">
                <strong class="block text-slate-950">{{ card.title }}</strong>
                <p class="m-0 mt-2 text-sm leading-6 text-slate-600">{{ card.body }}</p>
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
import { useRouter } from 'vue-router'
import AppSidebar from '../components/AppSidebar.vue'
import DashboardHeader from '../components/DashboardHeader.vue'
import { useAIContextStore } from '../features/ai-chat/composables/useAIContextStore'

const router = useRouter()
const aiContextStore = useAIContextStore()

const marketNews = [
  { source: '市場整理', time: '06/07 13:30', title: '電子權值震盪，AI 供應鏈維持人氣', summary: '大盤開高後震盪，資金沒有明顯撤出電子，但輪動速度變快，短線更適合題材選股。' },
  { source: '政策觀察', time: '06/07 11:10', title: '基建與電力題材再被市場點名', summary: '重電與電力設備族群再度升溫，資金正在尋找電子外的擴散方向。' },
]

const stockNews = [
  { symbol: '2330', name: '台積電', title: '供應鏈擴產訊號升溫', summary: '若市場把消息解讀為中期需求維持，權值股支撐會更穩。' },
  { symbol: '3017', name: '奇鋐', title: '散熱題材熱度延續', summary: '消息對情緒面偏正向，但股價已在高位區，仍需觀察追價風險。' },
]

const sectorNews = [
  { sector: 'AI 伺服器', title: 'AI 訂單題材再度升溫', summary: '關鍵不只是龍頭上漲，而是中游與零組件是否同步放量轉強。' },
  { sector: '金融', title: '高股息與壽險股表現分歧', summary: '金融仍偏防守型輪動，適合與高波動電子股做對照觀察。' },
]

const aiCards = [
  { title: '影響股票', body: '先鎖定新聞直接指向的龍頭股，再看是否擴散到供應鏈或同族群替代股。' },
  { title: '影響類股', body: '若題材只帶動少數股票，通常屬於情緒行情；若多檔同步轉強，才比較像趨勢輪動。' },
  { title: '風險提醒', body: '熱門新聞常在價格先反應之後才擴散，新聞頁需要搭配量價與籌碼確認。' },
]

function goToChat(query) {
  aiContextStore.openAIChatWithContext(router, {
    question: query,
    pageType: 'news',
    entityType: 'article',
    entityId: 'market-news',
    sourceView: 'NewsInsightsView',
    currentNews: 'market-news',
  })
}

function viewStock(symbol) {
  router.push({ name: 'stock-detail', params: { symbol } })
}

function goToSector(sectorName) {
  router.push({ name: 'sector-detail', params: { sectorName } })
}
</script>
