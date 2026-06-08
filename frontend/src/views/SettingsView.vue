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
              <h1 class="m-0 mt-2 text-4xl font-black text-slate-950 max-sm:text-3xl">Settings 使用者設定</h1>
              <p class="m-0 mt-3 max-w-4xl text-base leading-7 text-slate-600">
                這頁專門承接個人偏好、AI 回答風格與提醒規則。偏好是頁面內容，不是 sidebar 上的快捷 prompt。
              </p>
            </div>

            <button
              class="h-10 rounded-lg bg-slate-950 px-4 text-sm font-black text-white transition hover:bg-cyan-700"
              type="button"
              @click="goToChat('請根據我的投資風格、風險承受度與偏好產業，幫我調整 AI 分析建議。')"
            >
              用 AI 協助設定
            </button>
          </header>

          <section id="preferences" class="grid grid-cols-[minmax(0,1fr)_minmax(320px,.78fr)] gap-4 max-xl:grid-cols-1">
            <article class="rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
              <p class="m-0 text-xs font-black uppercase tracking-[.16em] text-cyan-700">頁內區塊</p>
              <h2 class="m-0 mt-2 text-2xl font-black text-slate-950">投資偏好</h2>
              <div class="mt-4 grid gap-3">
                <div v-for="item in preferences" :key="item.label" class="rounded-lg border border-slate-200 bg-slate-50 p-4">
                  <span class="block text-sm font-bold text-slate-500">{{ item.label }}</span>
                  <strong class="mt-2 block text-lg font-black text-slate-950">{{ item.value }}</strong>
                  <span class="mt-2 block text-sm text-slate-500">{{ item.note }}</span>
                </div>
              </div>
            </article>

            <article id="ai-settings" class="rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
              <p class="m-0 text-xs font-black uppercase tracking-[.16em] text-cyan-700">頁內區塊</p>
              <h2 class="m-0 mt-2 text-2xl font-black text-slate-950">AI 回答偏好</h2>
              <div class="mt-4 grid gap-3">
                <div v-for="item in aiSettings" :key="item.label" class="rounded-lg border border-slate-200 bg-slate-50 p-4">
                  <span class="block text-sm font-bold text-slate-500">{{ item.label }}</span>
                  <strong class="mt-2 block text-lg font-black text-slate-950">{{ item.value }}</strong>
                  <span class="mt-2 block text-sm text-slate-500">{{ item.note }}</span>
                </div>
              </div>
            </article>
          </section>

          <section id="notifications" class="rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
            <div class="flex flex-wrap items-end justify-between gap-3">
              <div>
                <p class="m-0 text-xs font-black uppercase tracking-[.16em] text-cyan-700">頁內區塊</p>
                <h2 class="m-0 mt-2 text-2xl font-black text-slate-950">通知設定</h2>
              </div>
              <span class="text-sm font-semibold text-slate-500">提醒屬於設定內容，不應佔用全站導覽層級。</span>
            </div>
            <div class="mt-4 grid grid-cols-3 gap-3 max-lg:grid-cols-1">
              <article v-for="item in notifications" :key="item.label" class="rounded-lg border border-slate-200 bg-slate-50 p-4">
                <strong class="block text-slate-950">{{ item.label }}</strong>
                <p class="m-0 mt-2 text-sm leading-6 text-slate-600">{{ item.body }}</p>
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

const preferences = [
  { label: '投資風格', value: '成長 + 波段', note: '偏好有題材延續與趨勢結構的股票。' },
  { label: '風險承受度', value: '中等', note: '可接受波動，但希望有清楚停損與分批節奏。' },
  { label: '偏好產業', value: '半導體 / AI 供應鏈 / 電力', note: 'AI 可優先從這些領域提供建議與比較。' },
]

const aiSettings = [
  { label: '回答長度', value: '中等偏精簡', note: '先給結論、理由、風險，再補追蹤重點。' },
  { label: '分析重點', value: '基本面 + 題材 + 籌碼', note: '技術面保留必要指標，不堆砌太多訊號。' },
  { label: '風險提醒', value: '開啟', note: 'AI 每次回答都應附上資料時間與主要風險。' },
]

const notifications = [
  { label: '股價提醒', body: '接近支撐、壓力或出現異常量價時通知。' },
  { label: '新聞提醒', body: '只保留可能影響持股與自選股的事件，避免純新聞噪音。' },
  { label: '每日摘要', body: '收盤後整理自選股、題材與市場風險，回到 AI Chat 繼續追問。' },
]

function goToChat(query) {
  aiContextStore.openAIChatWithContext(router, {
    question: query,
    pageType: 'settings',
    sourceView: 'SettingsView',
    userPreferences: {
      preferences,
      aiSettings,
      notifications,
    },
  })
}
</script>
