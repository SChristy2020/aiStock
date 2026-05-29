<template>
  <article class="rounded-lg border border-cyan-100/15 bg-slate-950/65 p-5">
    <div class="mb-3 flex items-start justify-between gap-4 max-md:block">
      <div>
        <h3 class="m-0 text-3xl font-black text-white">{{ chart.title }}</h3>
        <div class="mt-2 flex flex-wrap items-end gap-4">
          <strong class="text-5xl font-light leading-none" :class="isDown ? 'text-emerald-300' : 'text-red-300'">
            {{ chart.current }}
          </strong>
          <span class="pb-1 text-xl font-bold" :class="isDown ? 'text-emerald-300' : 'text-red-300'">
            {{ chart.change }}　{{ chart.changePercent }}
          </span>
        </div>
      </div>
      <div class="pt-2 text-right text-lg text-slate-100 max-md:mt-2 max-md:text-left">
        {{ chart.tradeValue }}
      </div>
    </div>

    <svg class="h-[330px] w-full overflow-visible" viewBox="0 0 760 330" role="img" aria-label="加權指數今日走勢">
      <defs>
        <linearGradient id="taiexArea" x1="0" x2="0" y1="0" y2="1">
          <stop offset="0%" stop-color="#93c5fd" stop-opacity="0.34" />
          <stop offset="100%" stop-color="#93c5fd" stop-opacity="0.04" />
        </linearGradient>
      </defs>

      <g class="text-slate-500">
        <line v-for="x in verticalGrid" :key="`v-${x}`" :x1="x" :x2="x" y1="22" y2="220" stroke="currentColor" stroke-opacity="0.18" />
        <line v-for="y in priceGrid" :key="`p-${y}`" x1="72" x2="720" :y1="y" :y2="y" stroke="currentColor" stroke-opacity="0.18" />
        <line x1="72" x2="720" y1="220" y2="220" stroke="currentColor" stroke-opacity="0.22" />
        <line x1="72" x2="720" y1="260" y2="260" stroke="currentColor" stroke-opacity="0.18" />
        <line x1="72" x2="720" y1="316" y2="316" stroke="currentColor" stroke-opacity="0.18" />
      </g>

      <path :d="areaPath" fill="url(#taiexArea)" />
      <path :d="linePath" fill="none" stroke="#93c5fd" stroke-linecap="round" stroke-linejoin="round" stroke-width="3" />
      <line
        v-if="previousCloseY"
        x1="72"
        x2="720"
        :y1="previousCloseY"
        :y2="previousCloseY"
        stroke="#64748b"
        stroke-dasharray="7 7"
        stroke-width="2"
      />

      <g>
        <rect
          v-for="bar in volumeBars"
          :key="bar.key"
          :x="bar.x"
          :y="bar.y"
          :width="bar.width"
          :height="bar.height"
          fill="#67e8f9"
          opacity="0.55"
          rx="1"
        />
      </g>

      <g class="text-[18px]">
        <text v-for="label in leftLabels" :key="label.text" x="54" :y="label.y" fill="currentColor" text-anchor="end" :class="label.class">
          {{ label.text }}
        </text>
        <text v-for="label in rightLabels" :key="label.text" x="742" :y="label.y" fill="currentColor" text-anchor="start" :class="label.class">
          {{ label.text }}
        </text>
        <text v-for="label in timeLabels" :key="label.text" :x="label.x" y="246" fill="#94a3b8" text-anchor="middle">
          {{ label.text }}
        </text>
        <text x="54" y="266" fill="#94a3b8" text-anchor="end">{{ maxVolumeLabel }}</text>
        <text x="54" y="318" fill="#94a3b8" text-anchor="end">0</text>
      </g>
    </svg>
  </article>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  chart: {
    type: Object,
    required: true,
  },
})

const chartPoints = computed(() => props.chart.points ?? [])
const isDown = computed(() => String(props.chart.change ?? '').startsWith('-'))
const priceGrid = [22, 88, 154, 220]
const verticalGrid = [72, 234, 396, 558, 720]

const values = computed(() => chartPoints.value.map((point) => Number(point.value)).filter(Number.isFinite))
const volumes = computed(() => chartPoints.value.map((point) => Number(point.volume) || 0))

const priceRange = computed(() => {
  const allValues = [...values.value, Number(props.chart.previousClose)].filter(Number.isFinite)
  const min = Math.min(...allValues)
  const max = Math.max(...allValues)
  const padding = Math.max((max - min) * 0.12, 20)
  return { min: min - padding, max: max + padding }
})

const maxVolume = computed(() => Math.max(...volumes.value, 1))

const plotPoints = computed(() => {
  const count = Math.max(chartPoints.value.length - 1, 1)
  return chartPoints.value.map((point, index) => ({
    x: 72 + (index / count) * 648,
    y: scalePrice(Number(point.value)),
  }))
})

const linePath = computed(() => {
  if (!plotPoints.value.length) return ''
  return plotPoints.value.map((point, index) => `${index === 0 ? 'M' : 'L'} ${point.x.toFixed(2)} ${point.y.toFixed(2)}`).join(' ')
})

const areaPath = computed(() => {
  if (!plotPoints.value.length) return ''
  const first = plotPoints.value[0]
  const last = plotPoints.value[plotPoints.value.length - 1]
  return `${linePath.value} L ${last.x.toFixed(2)} 220 L ${first.x.toFixed(2)} 220 Z`
})

const previousCloseY = computed(() => {
  const previousClose = Number(props.chart.previousClose)
  return Number.isFinite(previousClose) && previousClose > 0 ? scalePrice(previousClose) : null
})

const volumeBars = computed(() => {
  const count = Math.max(chartPoints.value.length, 1)
  const width = Math.max(2, 648 / count - 2)
  return chartPoints.value.map((point, index) => {
    const height = Math.max(((Number(point.volume) || 0) / maxVolume.value) * 56, 1)
    return {
      key: `${point.time}-${index}`,
      x: 72 + (index / Math.max(count - 1, 1)) * 648 - width / 2,
      y: 316 - height,
      width,
      height,
    }
  })
})

const leftLabels = computed(() => {
  return priceGrid.map((y, index) => {
    const value = priceRange.value.max - (index / (priceGrid.length - 1)) * (priceRange.value.max - priceRange.value.min)
    return {
      y: y + 6,
      text: Math.round(value).toString(),
      class: index === priceGrid.length - 1 ? 'text-emerald-300' : 'text-red-300',
    }
  })
})

const rightLabels = computed(() => {
  const previousClose = Number(props.chart.previousClose)
  return priceGrid.map((y, index) => {
    const value = priceRange.value.max - (index / (priceGrid.length - 1)) * (priceRange.value.max - priceRange.value.min)
    const percent = previousClose ? ((value - previousClose) / previousClose) * 100 : 0
    return {
      y: y + 6,
      text: `${percent >= 0 ? '+' : ''}${percent.toFixed(2)}%`,
      class: percent < 0 ? 'text-emerald-300' : 'text-red-300',
    }
  })
})

const timeLabels = computed(() => {
  const labels = ['10:00', '11:00', '12:00', '13:00']
  return labels.map((time) => {
    const index = chartPoints.value.findIndex((point) => point.time >= time)
    const ratio = index >= 0 ? index / Math.max(chartPoints.value.length - 1, 1) : 0
    return { text: time, x: 72 + ratio * 648 }
  })
})

const maxVolumeLabel = computed(() => {
  const value = maxVolume.value
  if (value >= 1_000_000) return `${(value / 1_000_000).toFixed(1)}M`
  if (value >= 10_000) return `${(value / 10_000).toFixed(0)}萬`
  return value.toLocaleString()
})

function scalePrice(value) {
  const range = priceRange.value.max - priceRange.value.min || 1
  return 220 - ((value - priceRange.value.min) / range) * 198
}
</script>
