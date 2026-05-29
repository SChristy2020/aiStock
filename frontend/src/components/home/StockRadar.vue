<template>
  <section id="rankings" class="mx-auto w-[min(1180px,calc(100%_-_32px))] overflow-x-auto pt-14 text-slate-100">
    <SectionHeader eyebrow="Stock Radar" title="台股排行" />
    <div class="mb-3.5 flex gap-2 overflow-x-auto pb-1" role="tablist" aria-label="台股排行分類">
      <button
        v-for="tab in tabs"
        :key="tab.key"
        class="min-h-10 flex-none rounded-lg border px-4 font-bold transition"
        :class="selectedTab === tab.key ? 'border-cyan-300/50 bg-cyan-300/20 text-cyan-200' : 'border-cyan-100/15 bg-white/10 text-slate-200/80 hover:bg-white/15'"
        type="button"
        @click="$emit('select-tab', tab.key)"
      >
        {{ tab.label }}
      </button>
    </div>

    <div class="min-w-[860px] overflow-hidden rounded-lg border border-cyan-100/15 bg-slate-50/95 text-slate-950 shadow-xl shadow-black/25" role="table" aria-label="排行清單">
      <div class="grid min-h-11 grid-cols-[1.2fr_0.7fr_0.7fr_1.4fr_1.4fr] items-center gap-3 bg-slate-950/5 px-4 py-3 text-sm font-extrabold text-slate-500" role="row">
        <span>股票</span>
        <span>價格</span>
        <span>漲跌</span>
        <span>亮點</span>
        <span>操作</span>
      </div>
      <div
        v-for="stock in stocks"
        :key="stock.symbol"
        class="grid min-h-16 grid-cols-[1.2fr_0.7fr_0.7fr_1.4fr_1.4fr] items-center gap-3 border-t border-slate-950/10 px-4 py-3"
        role="row"
      >
        <span>
          <strong class="block text-slate-950">{{ stock.symbol }}</strong>
          {{ stock.name }}
        </span>
        <span>{{ stock.price }}</span>
        <span :class="stock.change.startsWith('-') ? 'text-emerald-700' : 'text-red-700'">{{ stock.change }}</span>
        <span>{{ stock.reason }}</span>
        <span class="flex flex-wrap gap-2">
          <button class="min-h-9 rounded-lg border border-teal-800/15 bg-teal-900/10 px-3 font-bold text-teal-900" type="button" @click="$emit('ask-stock', stock)">
            問 AI
          </button>
          <button class="min-h-9 rounded-lg border border-teal-800/15 bg-teal-900/10 px-3 font-bold text-teal-900" type="button">自選</button>
          <button class="min-h-9 rounded-lg border border-teal-800/15 bg-teal-900/10 px-3 font-bold text-teal-900" type="button">分析</button>
        </span>
      </div>
    </div>
  </section>
</template>

<script setup>
import SectionHeader from './SectionHeader.vue'

defineProps({
  tabs: {
    type: Array,
    required: true,
  },
  selectedTab: {
    type: String,
    required: true,
  },
  stocks: {
    type: Array,
    required: true,
  },
})

defineEmits(['select-tab', 'ask-stock'])
</script>
