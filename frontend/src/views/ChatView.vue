<template>
  <main class="chat-page">
    <section class="chat-shell">
      <RouterLink class="back-link" to="/">返回首頁</RouterLink>
      <div class="chat-window">
        <p class="chat-kicker">AI 對話</p>
        <h1>新的台股分析對話</h1>
        <div class="message user-message">{{ prompt || '請幫我分析今天台股市場重點' }}</div>
        <div class="message ai-message">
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
