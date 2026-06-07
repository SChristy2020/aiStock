<template>
  <article
    class="chart-shell rounded-lg border shadow-sm"
    :class="[isCompact ? 'p-4' : 'p-5', articleThemeClass]"
  >
    <div class="flex items-start justify-between gap-4" :class="isCompact ? 'mb-2' : 'mb-3 max-md:block'">
      <div class="min-w-0">
        <h3 class="m-0 truncate font-black" :class="[isCompact ? 'text-lg' : 'text-3xl', titleThemeClass]">
          {{ chart.title }}
        </h3>
        <div class="mt-2 flex flex-wrap items-end gap-3">
          <strong
            class="font-light leading-none tabular-nums"
            :class="[isCompact ? 'text-3xl' : 'text-5xl', isDown ? 'text-emerald-300' : 'text-red-300']"
          >
            {{ chart.current }}
          </strong>
          <span
            class="font-bold tabular-nums"
            :class="[isCompact ? 'pb-0.5 text-base' : 'pb-1 text-xl', isDown ? 'text-emerald-300' : 'text-red-300']"
          >
            {{ chart.change }} / {{ chart.changePercent }}
          </span>
        </div>
      </div>
      <div class="shrink-0 pt-1 text-right font-bold" :class="[isCompact ? 'text-sm' : 'text-lg max-md:mt-2 max-md:text-left', metaThemeClass]">
        {{ chart.tradeValue }}
      </div>
    </div>

    <div ref="chartElement" class="w-full" :class="isCompact ? 'h-[150px]' : 'h-[260px] md:h-[330px]'"></div>
  </article>
</template>

<script setup>
import { BarChart, LineChart } from 'echarts/charts'
import { GridComponent, LegendComponent, TooltipComponent } from 'echarts/components'
import * as echarts from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useTheme } from '../../composables/useTheme'

echarts.use([BarChart, LineChart, GridComponent, LegendComponent, TooltipComponent, CanvasRenderer])

const props = defineProps({
  chart: {
    type: Object,
    required: true,
  },
  size: {
    type: String,
    default: 'large',
    validator: (value) => ['large', 'compact'].includes(value),
  },
})

const chartElement = ref(null)
let chartInstance = null

const { isDark } = useTheme()
const isCompact = computed(() => props.size === 'compact')
const isDown = computed(() => String(props.chart.change ?? '').startsWith('-'))
const points = computed(() => props.chart.points ?? [])
const hasVolume = computed(() => !isCompact.value && points.value.some((point) => Number(point.volume) > 0))
const articleThemeClass = computed(() => (isDark.value ? 'chart-shell--dark' : 'chart-shell--light'))
const titleThemeClass = computed(() => (isDark.value ? 'chart-title--dark' : 'chart-title--light'))
const metaThemeClass = computed(() => (isDark.value ? 'chart-meta--dark' : 'chart-meta--light'))

onMounted(() => {
  nextTick(() => {
    initChart()
    renderChart()
    window.addEventListener('resize', resizeChart)
  })
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', resizeChart)
  chartInstance?.dispose()
  chartInstance = null
})

watch(
  () => [props.chart, props.size],
  () => {
    nextTick(() => {
      renderChart()
      resizeChart()
    })
  },
  { deep: true }
)

watch(isDark, () => {
  nextTick(() => {
    renderChart()
    resizeChart()
  })
})

function initChart() {
  if (!chartElement.value || chartInstance) return
  chartInstance = echarts.init(chartElement.value, null, { renderer: 'canvas' })
}

function renderChart() {
  if (!chartInstance) return

  const labels = points.value.map((point) => point.time)
  const prices = points.value.map((point) => Number(point.value)).filter(Number.isFinite)
  const volumes = points.value.map((point) => Number(point.volume) || 0)
  const previousClose = Number(props.chart.previousClose)
  const finitePrices = [...prices, previousClose].filter(Number.isFinite)
  const minPrice = finitePrices.length ? Math.min(...finitePrices) : 0
  const maxPrice = finitePrices.length ? Math.max(...finitePrices) : 1
  const padding = Math.max((maxPrice - minPrice) * 0.12, isCompact.value ? 2 : 20)
  const showVolume = hasVolume.value
  const lineColor = isDark.value ? '#93c5fd' : '#60a5fa'
  const volumeColor = isDark.value ? 'rgba(103,232,249,0.55)' : 'rgba(14,165,233,0.42)'
  const axisLineColor = isDark.value ? 'rgba(148,163,184,0.45)' : 'rgba(148,163,184,0.34)'
  const gridLineColor = isDark.value ? 'rgba(148,163,184,0.14)' : 'rgba(148,163,184,0.18)'
  const axisLabelColor = isDark.value ? '#94a3b8' : '#64748b'
  const tooltipBackground = isDark.value ? 'rgba(15,23,42,0.92)' : 'rgba(255,255,255,0.97)'
  const tooltipBorder = isDark.value ? 'rgba(103,232,249,0.25)' : 'rgba(148,163,184,0.22)'
  const tooltipText = isDark.value ? '#e2e8f0' : '#334155'
  const markLineColor = isDark.value ? '#64748b' : '#94a3b8'

  chartInstance.setOption(
    {
      animation: false,
      backgroundColor: 'transparent',
      color: [lineColor, volumeColor],
      tooltip: {
        trigger: 'axis',
        axisPointer: {
          type: 'cross',
          lineStyle: { color: axisLineColor },
          crossStyle: { color: axisLineColor },
        },
        backgroundColor: tooltipBackground,
        borderColor: tooltipBorder,
        textStyle: { color: tooltipText },
        formatter: formatTooltip,
      },
      axisPointer: showVolume ? { link: [{ xAxisIndex: [0, 1] }] } : undefined,
      legend: { show: false },
      grid: showVolume
        ? [
            { left: 64, right: 64, top: 16, height: 205 },
            { left: 64, right: 64, top: 260, height: 48 },
          ]
        : {
            left: isCompact.value ? 44 : 64,
            right: isCompact.value ? 18 : 64,
            top: isCompact.value ? 12 : 18,
            bottom: isCompact.value ? 24 : 36,
          },
      xAxis: buildXAxis(labels, showVolume, axisLineColor, axisLabelColor, gridLineColor),
      yAxis: buildYAxis(minPrice, maxPrice, padding, previousClose, showVolume, gridLineColor, axisLabelColor),
      series: buildSeries(prices, volumes, previousClose, showVolume, lineColor, volumeColor, markLineColor),
    },
    true
  )
}

function buildXAxis(labels, showVolume, axisLineColor, axisLabelColor, gridLineColor) {
  const lineAxis = {
    type: 'category',
    boundaryGap: false,
    data: labels,
    axisLine: { lineStyle: { color: axisLineColor } },
    axisTick: { show: false },
    axisLabel: {
      color: axisLabelColor,
      fontSize: isCompact.value ? 11 : 13,
      hideOverlap: true,
      interval: labelInterval,
    },
    splitLine: {
      show: true,
      lineStyle: { color: gridLineColor },
    },
  }

  if (!showVolume) return lineAxis

  return [
    lineAxis,
    {
      type: 'category',
      gridIndex: 1,
      boundaryGap: true,
      data: labels,
      axisLine: { lineStyle: { color: axisLineColor } },
      axisTick: { show: false },
      axisLabel: { show: false },
      splitLine: {
        show: true,
        lineStyle: { color: gridLineColor },
      },
    },
  ]
}

function buildYAxis(minPrice, maxPrice, padding, previousClose, showVolume, gridLineColor, axisLabelColor) {
  const leftAxis = {
    type: 'value',
    min: Math.floor(minPrice - padding),
    max: Math.ceil(maxPrice + padding),
    splitNumber: isCompact.value ? 2 : 3,
    axisLabel: {
      color: (value) => (value < previousClose ? '#86efac' : '#fca5a5'),
      fontSize: isCompact.value ? 11 : 13,
      formatter: (value) => formatAxisPrice(value),
    },
    splitLine: {
        lineStyle: { color: gridLineColor },
    },
  }

  const rightAxis = {
    ...leftAxis,
    position: 'right',
    axisLabel: isCompact.value
      ? { show: false }
      : {
          color: (value) => (value < previousClose ? '#86efac' : '#fca5a5'),
          fontSize: 13,
          formatter: (value) => {
            if (!previousClose) return '0.00%'
            const percent = ((value - previousClose) / previousClose) * 100
            return `${percent >= 0 ? '+' : ''}${percent.toFixed(2)}%`
          },
        },
    splitLine: { show: false },
  }

  if (!showVolume) return [leftAxis, rightAxis]

  return [
    leftAxis,
    rightAxis,
    {
      type: 'value',
      gridIndex: 1,
      splitNumber: 2,
      axisLabel: {
        color: axisLabelColor,
        fontSize: 12,
        formatter: formatVolumeAxis,
      },
      splitLine: {
        lineStyle: { color: gridLineColor },
      },
    },
  ]
}

function buildSeries(prices, volumes, previousClose, showVolume, lineColor, volumeColor, markLineColor) {
  const lineSeries = {
    name: props.chart.title || '指數',
    type: 'line',
    data: prices,
    smooth: true,
    showSymbol: false,
    lineStyle: { width: isCompact.value ? 2 : 3, color: lineColor },
    areaStyle: {
      color: {
        type: 'linear',
        x: 0,
        y: 0,
        x2: 0,
        y2: 1,
        colorStops: [
          { offset: 0, color: isDark.value ? 'rgba(147,197,253,0.34)' : 'rgba(96,165,250,0.22)' },
          { offset: 1, color: isDark.value ? 'rgba(147,197,253,0.04)' : 'rgba(96,165,250,0.02)' },
        ],
      },
    },
    markLine: Number.isFinite(previousClose)
      ? {
          symbol: 'none',
          silent: true,
          lineStyle: { color: markLineColor, type: 'dashed', width: 1 },
          label: { show: false },
          data: [{ yAxis: previousClose }],
        }
      : undefined,
  }

  if (!showVolume) return [lineSeries]

  return [
    lineSeries,
    {
      name: '成交量',
      type: 'bar',
      xAxisIndex: 1,
      yAxisIndex: 2,
      data: volumes,
      barWidth: '70%',
      itemStyle: {
        color: volumeColor,
        borderRadius: [2, 2, 0, 0],
      },
    },
  ]
}

function resizeChart() {
  chartInstance?.resize()
}

function labelInterval(_index, value) {
  const label = String(value)
  if (points.value.length <= 8) return true
  if (isCompact.value) return false
  if (label.includes('/')) return true
  return ['09:00', '10:00', '11:00', '12:00', '13:00', '13:30'].includes(label)
}

function formatAxisPrice(value) {
  if (Math.abs(value) >= 1000) return Math.round(value).toLocaleString()
  return Number(value).toFixed(0)
}

function formatTooltip(params) {
  const items = Array.isArray(params) ? params : [params]
  const time = items[0]?.axisValue ?? ''
  const priceItem = items.find((item) => item.seriesType === 'line')
  const point = points.value.find((item) => item.time === time)
  const price = Number(priceItem?.value)
  const volume = Number(point?.volume)
  const priceLine = Number.isFinite(price)
    ? `<div class="echarts-tooltip-row"><span>指數</span><strong>${price.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}</strong></div>`
    : ''
  const volumeLine = Number.isFinite(volume) && volume > 0
    ? `<div class="echarts-tooltip-row"><span>成交量</span><strong>${formatVolumeTooltip(volume)}</strong></div>`
    : ''

  return `
    <div class="echarts-tooltip">
      <div class="echarts-tooltip-time">${time}</div>
      ${priceLine}
      ${volumeLine}
    </div>
  `
}

function formatVolumeAxis(value) {
  if (value >= 1_000_000) return `${(value / 1_000_000).toFixed(1)}M`
  if (value >= 10_000) return `${Math.round(value / 10_000)}萬`
  return value.toLocaleString()
}

function formatVolumeTooltip(value) {
  if (value >= 10_000) return `${(value / 10_000).toFixed(1)} 萬張`
  return `${value.toLocaleString()} 張`
}
</script>

<style scoped>
:global([data-theme="dark"] .chart-shell--dark) {
  border-color: rgba(165, 243, 252, 0.15);
  background: rgba(2, 6, 23, 0.68);
  color: #e2e8f0;
}

:global([data-theme="light"] .chart-shell--light) {
  border-color: #d7e1ee;
  background: #ffffff;
  color: #0f172a;
}

:global([data-theme="dark"] .chart-title--dark) {
  color: #f8fafc;
}

:global([data-theme="light"] .chart-title--light) {
  color: #0f172a;
}

:global([data-theme="dark"] .chart-meta--dark) {
  color: #cbd5e1;
}

:global([data-theme="light"] .chart-meta--light) {
  color: #334155;
}

:deep(.echarts-tooltip) {
  min-width: 160px;
}

:global([data-theme="dark"] .echarts-tooltip-time) {
  margin-bottom: 8px;
  color: #e2e8f0;
  font-size: 15px;
  font-weight: 800;
}

:global([data-theme="light"] .echarts-tooltip-time) {
  margin-bottom: 8px;
  color: #0f172a;
  font-size: 15px;
  font-weight: 800;
}

:global([data-theme="dark"] .echarts-tooltip-row) {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 18px;
  color: #cbd5e1;
  font-size: 14px;
  line-height: 1.8;
}

:global([data-theme="light"] .echarts-tooltip-row) {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 18px;
  color: #475569;
  font-size: 14px;
  line-height: 1.8;
}

:global([data-theme="dark"] .echarts-tooltip-row strong) {
  color: #f8fafc;
  font-size: 15px;
}

:global([data-theme="light"] .echarts-tooltip-row strong) {
  color: #0f172a;
  font-size: 15px;
}
</style>
