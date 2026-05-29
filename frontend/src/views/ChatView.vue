<template>
  <main class="grid min-h-screen place-items-center bg-slate-950 text-slate-100">
    <section class="w-[min(820px,calc(100%_-_32px))]">
      <RouterLink class="mb-4 inline-block font-extrabold text-cyan-300 no-underline" to="/">返回首頁</RouterLink>
      <div class="rounded-lg border border-cyan-100/15 bg-slate-900/80 p-7">
        <p class="m-0 font-extrabold text-cyan-300">AI 對話</p>
        <h1 class="my-6 text-3xl font-black">新的台股分析對話</h1>
        <div class="ml-auto my-3 w-fit max-w-[76%] rounded-lg bg-teal-700 px-4 py-3 leading-7 text-slate-100 max-sm:max-w-full">
          {{ prompt || '請幫我分析今天台股市場重點' }}
        </div>
        <div class="my-3 w-fit max-w-[76%] rounded-lg bg-white/10 px-4 py-3 leading-7 max-sm:max-w-full">
          AI 對話頁已建立。下一步可以把後端串接行情、新聞、財報與技術指標資料，再由模型產生完整回答。
        </div>
      </div>
    </section>
  </main>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()
const prompt = computed(() => route.query.q || '')
</script>
