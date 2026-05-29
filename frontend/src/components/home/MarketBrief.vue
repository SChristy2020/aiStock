<template>
  <section id="market" class="mx-auto w-[min(1180px,calc(100%_-_32px))] rounded-lg border border-cyan-100/15 bg-slate-50/95 p-6 text-slate-950 shadow-2xl shadow-black/25">
    <SectionHeader eyebrow="Market Brief" title="今天市場發生什麼事" />
    <p class="mb-5 rounded-lg border border-amber-300/35 border-l-4 border-l-amber-400 bg-amber-300/10 px-5 py-4 leading-8">
      {{ summary }}
    </p>
    <div class="grid grid-cols-6 gap-2.5 max-lg:grid-cols-2 max-sm:grid-cols-1">
      <article
        v-for="item in stats"
        :key="item.label"
        class="min-h-28 rounded-lg border border-slate-950/10 bg-white/60 p-4"
      >
        <span class="text-sm text-slate-500">{{ item.label }}</span>
        <strong class="my-3 block text-[21px] font-black">{{ item.value }}</strong>
        <em class="not-italic font-extrabold" :class="changeClass(item.changeClass)">
          {{ item.change }}
        </em>
      </article>
    </div>
  </section>
</template>

<script setup>
import SectionHeader from './SectionHeader.vue'

defineProps({
  summary: {
    type: String,
    required: true,
  },
  stats: {
    type: Array,
    required: true,
  },
})

function changeClass(value) {
  return value === 'down' ? 'text-emerald-700' : 'text-red-700'
}
</script>
