<template>
  <section id="sectors" class="mx-auto w-[min(1180px,calc(100%_-_32px))] pt-14 text-slate-100">
    <SectionHeader eyebrow="Sector Flow" title="類股行情" />
    <div class="grid grid-cols-3 gap-3.5 max-lg:grid-cols-1">
      <article
        v-for="sector in sectors"
        :key="sector.name"
        class="min-h-48 rounded-lg border border-cyan-100/15 bg-slate-950/75 p-5 shadow-xl shadow-black/20 backdrop-blur-xl"
      >
        <div class="flex justify-between gap-4">
          <h3 class="m-0 text-xl font-black">{{ sector.name }}</h3>
          <strong class="text-2xl" :class="sector.change >= 0 ? 'text-red-300' : 'text-emerald-300'">
            {{ formatPercent(sector.change) }}
          </strong>
        </div>
        <p class="my-4 min-h-14 leading-7 text-slate-200/75">{{ sector.note }}</p>
        <div class="flex justify-between gap-3 text-sm text-slate-400">
          <span>量能 {{ sector.volume }}</span>
          <span>{{ sector.hotStocks.join(' / ') }}</span>
        </div>
      </article>
    </div>
  </section>
</template>

<script setup>
import SectionHeader from './SectionHeader.vue'

defineProps({
  sectors: {
    type: Array,
    required: true,
  },
})

function formatPercent(value) {
  return `${value >= 0 ? '+' : ''}${value.toFixed(1)}%`
}
</script>
