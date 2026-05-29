<template>
  <section id="market" class="mx-auto w-[min(1180px,calc(100%_-_32px))] rounded-lg border border-cyan-100/20 bg-slate-950/80 p-6 text-slate-100 shadow-2xl shadow-black/25 backdrop-blur-xl">
    <SectionHeader eyebrow="Market Brief" title="今天市場發生什麼事" />
    <p class="mb-5 rounded-lg border border-amber-300/35 border-l-4 border-l-amber-400 bg-amber-300/10 px-5 py-4 text-lg leading-8 text-slate-100">
      {{ summary }}
    </p>
    <div class="grid grid-cols-[minmax(0,1fr)_minmax(320px,420px)] gap-4 max-xl:grid-cols-1">
      <TaiexTrendChart v-if="chart" :chart="chart" />
      <div class="grid grid-cols-2 content-start gap-3 max-sm:grid-cols-1">
        <article
          v-for="item in secondaryStats"
          :key="item.label"
          class="min-h-32 rounded-lg border border-cyan-100/15 bg-white/8 p-4"
        >
          <span class="text-base font-bold text-slate-300">{{ item.label }}</span>
          <strong class="my-3 block text-[25px] font-black text-white">{{ item.value }}</strong>
          <em class="not-italic font-extrabold" :class="changeClass(item.changeClass)">
            {{ item.change }}
          </em>
        </article>
      </div>
    </div>
  </section>
</template>

<script setup>
import { computed } from 'vue'
import SectionHeader from './SectionHeader.vue'
import TaiexTrendChart from './TaiexTrendChart.vue'

const props = defineProps({
  summary: {
    type: String,
    required: true,
  },
  stats: {
    type: Array,
    required: true,
  },
  chart: {
    type: Object,
    default: null,
  },
})

const secondaryStats = computed(() => props.stats.filter((item) => item.label !== '加權指數'))

function changeClass(value) {
  return value === 'down' ? 'text-emerald-300' : 'text-red-300'
}
</script>
