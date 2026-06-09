<template>
  <section id="rankings" class="mx-auto w-[min(1180px,calc(100%_-_32px))] pt-14 text-slate-100">
    <SectionHeader eyebrow="Stock Radar" title="台股排行" />
    <div class="mb-4 flex gap-2 overflow-x-auto pb-1 [scrollbar-width:thin]" role="tablist" aria-label="台股排行分類">
      <button
        v-for="tab in tabs"
        :key="tab.key"
        class="min-h-10 flex-none rounded-lg border px-4 text-sm font-extrabold tracking-wide transition"
        :class="selectedTab === tab.key ? 'border-cyan-300/60 bg-cyan-300/20 text-cyan-100 shadow-lg shadow-cyan-950/40' : 'border-cyan-100/15 bg-white/8 text-slate-300 hover:border-cyan-200/30 hover:bg-white/12'"
        type="button"
        @click="$emit('select-tab', tab.key)"
      >
        {{ tab.label }}
      </button>
    </div>

    <div class="overflow-hidden rounded-lg border border-cyan-100/15 bg-slate-950/78 shadow-2xl shadow-black/30 backdrop-blur-xl">
      <div class="overflow-x-auto">
        <div class="min-w-[900px]" role="table" aria-label="排行清單">
          <div class="sticky top-0 z-10 grid min-h-12 grid-cols-[1.05fr_0.55fr_0.65fr_1.5fr_1.1fr] items-center gap-4 border-b border-cyan-100/10 bg-slate-900/95 px-5 text-sm font-extrabold text-slate-400" role="row">
            <span>股票</span>
            <span class="text-right">價格</span>
            <span class="text-right">漲跌</span>
            <span>亮點</span>
            <span>操作</span>
          </div>
          <div class="max-h-[620px] overflow-y-auto [scrollbar-color:rgba(103,232,249,.55)_rgba(15,23,42,.65)] [scrollbar-width:thin]">
            <div
              v-for="(stock, index) in stocks"
              :key="stock.symbol"
              class="group grid min-h-16 grid-cols-[1.05fr_0.55fr_0.65fr_1.5fr_1.1fr] items-center gap-4 border-b border-cyan-100/8 px-5 py-3 text-slate-200 transition-colors duration-150 hover:bg-slate-900/96 hover:shadow-[inset_3px_0_0_rgba(103,232,249,0.72)]"
              role="row"
            >
              <span class="flex items-center gap-3">
                <em class="grid size-8 place-items-center rounded-md border border-cyan-100/10 bg-white/6 text-xs font-black not-italic text-slate-400">
                  {{ index + 1 }}
                </em>
                <span>
                  <strong class="block text-lg font-black text-white group-hover:text-cyan-100">{{ stock.symbol }}</strong>
                  <span class="text-sm font-semibold text-slate-400 group-hover:text-slate-200">{{ stock.name }}</span>
                </span>
              </span>
              <span class="text-right font-bold tabular-nums text-slate-100 group-hover:text-white">{{ stock.price }}</span>
              <span class="text-right font-black tabular-nums" :class="stock.change.startsWith('-') ? 'text-emerald-300' : 'text-red-300'">{{ stock.change }}</span>
              <span class="leading-6 text-slate-300 group-hover:text-slate-100">{{ stock.reason }}</span>
              <span class="flex flex-wrap gap-2">
                <button class="min-h-8 rounded-md border border-cyan-100/15 bg-cyan-300/10 px-3 text-sm font-extrabold text-cyan-100 transition hover:bg-cyan-300/18" type="button" @click="$emit('ask-stock', stock)">
                  問 AI
                </button>
                <button class="min-h-8 rounded-md border border-cyan-100/10 bg-white/6 px-3 text-sm font-extrabold text-slate-200 transition hover:bg-white/12" type="button">自選</button>
                <button class="min-h-8 rounded-md border border-cyan-100/10 bg-white/6 px-3 text-sm font-extrabold text-slate-200 transition hover:bg-white/12" type="button" @click="$emit('view-stock', stock)">詳情</button>
              </span>
            </div>
          </div>
        </div>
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

defineEmits(['select-tab', 'ask-stock', 'view-stock'])
</script>
