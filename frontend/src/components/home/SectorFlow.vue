<template>
  <section id="sectors" class="mx-auto w-[min(1180px,calc(100%_-_32px))] pt-14 text-slate-100">
    <SectionHeader eyebrow="Sector Flow" title="類股資金流向" />
    <div class="mb-4 flex items-center justify-between gap-3 max-sm:flex-col max-sm:items-start">
      <p class="m-0 text-sm text-slate-300">點選任一類股可進入主題頁，查看排行、成分股、題材與 AI 解讀。</p>
      <div class="flex items-center gap-2">
        <button
          class="min-h-10 rounded-lg border border-cyan-100/15 bg-white/8 px-4 font-bold text-slate-100 disabled:cursor-not-allowed disabled:opacity-40"
          type="button"
          :disabled="currentPage === 0"
          @click="goToPage(currentPage - 1)"
        >
          上一頁
        </button>
        <span class="min-w-16 text-center text-sm text-slate-300">{{ currentPage + 1 }} / {{ totalPages }}</span>
        <button
          class="min-h-10 rounded-lg border border-cyan-100/15 bg-cyan-300/15 px-4 font-bold text-cyan-100 disabled:cursor-not-allowed disabled:opacity-40"
          type="button"
          :disabled="currentPage >= totalPages - 1"
          @click="goToPage(currentPage + 1)"
        >
          下一頁
        </button>
      </div>
    </div>
    <div
      ref="scroller"
      class="overflow-x-auto scroll-smooth snap-x snap-mandatory [scrollbar-width:none] [&::-webkit-scrollbar]:hidden"
      @scroll.passive="handleScroll"
    >
      <div class="flex">
        <div
          v-for="(page, pageIndex) in sectorPages"
          :key="pageIndex"
          class="grid min-w-full snap-start grid-cols-3 gap-3.5 max-lg:grid-cols-1"
        >
          <button
            v-for="sector in page"
            :key="sector.name"
            class="min-h-56 rounded-lg border border-cyan-100/15 bg-slate-950/75 p-5 text-left shadow-xl shadow-black/20 backdrop-blur-xl transition hover:border-cyan-300/45 hover:bg-cyan-300/10"
            type="button"
            @click="$emit('select-sector', sector)"
          >
            <div class="flex justify-between gap-4">
              <h3 class="m-0 text-xl font-black">{{ sector.name }}</h3>
              <strong class="text-2xl" :class="sector.change >= 0 ? 'text-red-300' : 'text-emerald-300'">
                {{ formatPercent(sector.change) }}
              </strong>
            </div>
            <div class="my-4 grid grid-cols-[minmax(0,1fr)_150px] gap-4 max-sm:grid-cols-1">
              <p class="m-0 min-h-14 leading-7 text-slate-200/75">{{ sector.note }}</p>
              <SectorSparkline :points="sector.trend" />
            </div>
            <div class="flex justify-between gap-3 text-sm text-slate-400">
              <span>資金 {{ sector.volume }}</span>
              <span>{{ sector.hotStocks?.join(' / ') }}</span>
            </div>
          </button>
        </div>
      </div>
    </div>
  </section>
</template>

<script setup>
import { computed, nextTick, ref, watch } from 'vue'
import SectionHeader from './SectionHeader.vue'
import SectorSparkline from './SectorSparkline.vue'

const props = defineProps({
  sectors: {
    type: Array,
    required: true,
  },
})

defineEmits(['select-sector'])

const pageSize = 9
const currentPage = ref(0)
const scroller = ref(null)
const sectorPages = computed(() => {
  const pages = []
  for (let index = 0; index < props.sectors.length; index += pageSize) {
    pages.push(props.sectors.slice(index, index + pageSize))
  }
  return pages.length ? pages : [[]]
})
const totalPages = computed(() => sectorPages.value.length)

watch(
  () => props.sectors.length,
  () => {
    if (currentPage.value > totalPages.value - 1) {
      currentPage.value = Math.max(totalPages.value - 1, 0)
    }
    nextTick(() => goToPage(currentPage.value))
  }
)

function goToPage(page) {
  const nextPage = Math.min(Math.max(page, 0), totalPages.value - 1)
  currentPage.value = nextPage
  if (scroller.value) {
    scroller.value.scrollTo({
      left: scroller.value.clientWidth * nextPage,
      behavior: 'smooth',
    })
  }
}

function handleScroll() {
  if (!scroller.value) return
  const page = Math.round(scroller.value.scrollLeft / Math.max(scroller.value.clientWidth, 1))
  currentPage.value = Math.min(Math.max(page, 0), totalPages.value - 1)
}

function formatPercent(value) {
  const number = Number(value) || 0
  return `${number >= 0 ? '+' : ''}${number.toFixed(1)}%`
}
</script>
