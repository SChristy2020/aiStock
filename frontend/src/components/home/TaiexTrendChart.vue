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

    <div ref="chartElement" class="h-[360px] w-full"></div>
  </article>
</template>

<script setup>
import { BarChart, LineChart } from 'echarts/charts'
import {
  GridComponent,
  LegendComponent,
  TooltipComponent,
} from 'echarts/components'
import * as echarts from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'

echarts.use([BarChart, LineChart, GridComponent, LegendComponent, TooltipComponent, CanvasRenderer])

const props = defineProps({
  chart: {
    type: Object,
    required: true,
  },
})

const chartElement = ref(null)
let chartInstance = null

const isDown = computed(() => String(props.chart.change ?? '').startsWith('-'))
const points = computed(() => props.chart.points ?? [])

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
  () => props.chart,
  () => renderChart(),
  { deep: true }
)

function initChart() {
  if (!chartElement.value || chartInstance) return
  chartInstance = echarts.init(chartElement.value, null, { renderer: 'canvas' })
}

function renderChart() {
  if (!chartInstance) return

  const labels = points.value.map((point) => point.time)
  const prices = points.value.map((point) => Number(point.value))
  const volumes = points.value.map((point) => Number(point.volume) || 0)
  const previousClose = Number(props.chart.previousClose)
  const finitePrices = [...prices, previousClose].filter(Number.isFinite)
  const minPrice = Math.min(...finitePrices)
  const maxPrice = Math.max(...finitePrices)
  const padding = Math.max((maxPrice - minPrice) * 0.12, 20)

  chartInstance.setOption({
    animation: false,
    backgroundColor: 'transparent',
    color: ['#93c5fd', '#67e8f9'],
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'cross',
        lineStyle: { color: 'rgba(148,163,184,0.45)' },
        crossStyle: { color: 'rgba(148,163,184,0.45)' },
      },
      backgroundColor: 'rgba(15,23,42,0.92)',
      borderColor: 'rgba(103,232,249,0.25)',
      textStyle: { color: '#e2e8f0' },
      formatter: formatTooltip,
    },
    axisPointer: {
      link: [{ xAxisIndex: [0, 1] }],
    },
    legend: {
      show: false,
    },
    grid: [
      { left: 64, right: 64, top: 18, height: 210 },
      { left: 64, right: 64, top: 270, height: 60 },
    ],
    xAxis: [
      {
        type: 'category',
        boundaryGap: false,
        data: labels,
        axisLine: { lineStyle: { color: 'rgba(148,163,184,0.25)' } },
        axisTick: { show: false },
        axisLabel: {
          color: '#94a3b8',
          fontSize: 14,
          interval: (_index, value) => ['10:00', '11:00', '12:00', '13:00'].includes(value),
        },
        splitLine: {
          show: true,
          lineStyle: { color: 'rgba(148,163,184,0.14)' },
        },
      },
      {
        type: 'category',
        gridIndex: 1,
        boundaryGap: true,
        data: labels,
        axisLine: { lineStyle: { color: 'rgba(148,163,184,0.2)' } },
        axisTick: { show: false },
        axisLabel: { show: false },
        splitLine: {
          show: true,
          lineStyle: { color: 'rgba(148,163,184,0.12)' },
        },
      },
    ],
    yAxis: [
      {
        type: 'value',
        min: Math.floor(minPrice - padding),
        max: Math.ceil(maxPrice + padding),
        splitNumber: 3,
        axisLabel: {
          color: (value) => (value < previousClose ? '#86efac' : '#fca5a5'),
          fontSize: 14,
          formatter: (value) => Math.round(value).toString(),
        },
        splitLine: {
          lineStyle: { color: 'rgba(148,163,184,0.14)' },
        },
      },
      {
        type: 'value',
        min: Math.floor(minPrice - padding),
        max: Math.ceil(maxPrice + padding),
        splitNumber: 3,
        position: 'right',
        axisLabel: {
          color: (value) => (value < previousClose ? '#86efac' : '#fca5a5'),
          fontSize: 14,
          formatter: (value) => {
            if (!previousClose) return '0.00%'
            const percent = ((value - previousClose) / previousClose) * 100
            return `${percent >= 0 ? '+' : ''}${percent.toFixed(2)}%`
          },
        },
        splitLine: { show: false },
      },
      {
        type: 'value',
        gridIndex: 1,
        splitNumber: 2,
        axisLabel: {
          color: '#94a3b8',
          fontSize: 14,
          formatter: formatVolumeAxis,
        },
        splitLine: {
          lineStyle: { color: 'rgba(148,163,184,0.12)' },
        },
      },
    ],
    series: [
      {
        name: '加權指數',
        type: 'line',
        data: prices,
        smooth: true,
        showSymbol: false,
        lineStyle: { width: 3, color: '#93c5fd' },
        areaStyle: {
          color: {
            type: 'linear',
            x: 0,
            y: 0,
            x2: 0,
            y2: 1,
            colorStops: [
              { offset: 0, color: 'rgba(147,197,253,0.34)' },
              { offset: 1, color: 'rgba(147,197,253,0.04)' },
            ],
          },
        },
        markLine: Number.isFinite(previousClose)
          ? {
              symbol: 'none',
              silent: true,
              lineStyle: { color: '#64748b', type: 'dashed', width: 2 },
              label: { show: false },
              data: [{ yAxis: previousClose }],
            }
          : undefined,
      },
      {
        name: '成交量',
        type: 'bar',
        xAxisIndex: 1,
        yAxisIndex: 2,
        data: volumes,
        barWidth: '70%',
        itemStyle: {
          color: 'rgba(103,232,249,0.55)',
          borderRadius: [2, 2, 0, 0],
        },
      },
    ],
  })
}

function resizeChart() {
  chartInstance?.resize()
}

function formatTooltip(params) {
  const items = Array.isArray(params) ? params : [params]
  const time = items[0]?.axisValue ?? ''
  const priceItem = items.find((item) => item.seriesName === '加權指數')
  const point = points.value.find((item) => item.time === time)
  const price = Number(priceItem?.value)
  const volume = Number(point?.volume)
  const priceLine = Number.isFinite(price)
    ? `<div class="echarts-tooltip-row"><span>● 加權指數</span><strong>${price.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}</strong></div>`
    : ''
  const volumeLine = Number.isFinite(volume)
    ? `<div class="echarts-tooltip-row"><span>● 成交量</span><strong>${formatVolumeTooltip(volume)}</strong></div>`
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
:deep(.echarts-tooltip) {
  min-width: 180px;
}

:deep(.echarts-tooltip-time) {
  margin-bottom: 8px;
  color: #e2e8f0;
  font-size: 16px;
  font-weight: 800;
}

:deep(.echarts-tooltip-row) {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 18px;
  color: #cbd5e1;
  font-size: 14px;
  line-height: 1.8;
}

:deep(.echarts-tooltip-row strong) {
  color: #f8fafc;
  font-size: 15px;
}
</style>
