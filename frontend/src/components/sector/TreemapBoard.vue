<template>
  <div class="rounded-[32px] border border-cyan-100/15 bg-slate-950/78 p-4">
    <button
      v-if="breadcrumbLabel"
      class="mb-4 flex min-h-11 w-full items-center justify-between rounded-[18px] border border-cyan-100/12 bg-slate-950/88 px-4 text-left shadow-lg shadow-slate-950/20 transition hover:border-cyan-300/35 hover:bg-cyan-300/12"
      type="button"
      @click="$emit('back')"
    >
      <span class="text-sm font-black uppercase tracking-[.16em] text-cyan-300">返回上一層板塊</span>
      <span class="truncate pl-4 text-base font-black text-white">{{ breadcrumbLabel }}</span>
    </button>
    <div ref="chartElement" class="h-[560px] w-full max-lg:h-[480px] max-sm:h-[420px]"></div>
  </div>
</template>

<script setup>
import { TreemapChart } from 'echarts/charts'
import { TooltipComponent } from 'echarts/components'
import * as echarts from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useTheme } from '../../composables/useTheme'

echarts.use([TreemapChart, TooltipComponent, CanvasRenderer])

const props = defineProps({
  nodes: {
    type: Array,
    default: () => [],
  },
  breadcrumbLabel: {
    type: String,
    default: '',
  },
})

const emit = defineEmits(['select', 'back'])
const { isDark } = useTheme()

const chartElement = ref(null)
let chartInstance = null
let resizeObserver = null

onMounted(() => {
  nextTick(() => {
    initChart()
    renderChart()
    observeResize()
  })
})

onBeforeUnmount(() => {
  resizeObserver?.disconnect()
  resizeObserver = null
  chartInstance?.dispose()
  chartInstance = null
})

watch(
  () => props.nodes,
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
  chartInstance.on('click', (params) => {
    const node = params?.data
    if (!node?.payload) return
    emit('select', node.payload)
  })
}

function observeResize() {
  if (!chartElement.value || typeof ResizeObserver === 'undefined') return
  resizeObserver = new ResizeObserver(() => resizeChart())
  resizeObserver.observe(chartElement.value)
}

function renderChart() {
  if (!chartInstance) return

  const labelColor = isDark.value ? '#f8fafc' : '#0f172a'
  const upperLabelColor = isDark.value ? '#dbeafe' : '#334155'
  const tooltipBackground = isDark.value ? 'rgba(15,23,42,0.96)' : 'rgba(255,255,255,0.98)'
  const tooltipBorder = isDark.value ? 'rgba(148,163,184,0.28)' : 'rgba(148,163,184,0.18)'
  const tooltipText = isDark.value ? '#e2e8f0' : '#334155'
  const itemBorder = isDark.value ? 'rgba(226,232,240,0.88)' : 'rgba(241,245,249,0.85)'
  const levelBorder = isDark.value ? 'rgba(186,230,253,0.35)' : '#d9f3ef'
  const upperLabelBackground = isDark.value ? 'rgba(15,23,42,0.92)' : 'rgba(255,255,255,0.86)'
  const upperLabelBorder = isDark.value ? 'rgba(51,65,85,0.85)' : 'rgba(226,232,240,0.9)'

  chartInstance.setOption(
    {
      animation: false,
      backgroundColor: 'transparent',
      tooltip: {
        trigger: 'item',
        backgroundColor: tooltipBackground,
        borderColor: tooltipBorder,
        textStyle: {
          color: tooltipText,
          fontFamily: 'inherit',
        },
        formatter: (params) => buildTooltip(params.data),
      },
      series: [
        {
          type: 'treemap',
          roam: false,
          nodeClick: false,
          breadcrumb: { show: false },
          data: props.nodes,
          sort: 'desc',
          visibleMin: 12,
          colorMappingBy: 'value',
          label: {
            show: true,
            formatter: (params) => params.data?.label || params.name,
            color: labelColor,
            fontWeight: 800,
            fontSize: 18,
            lineHeight: 28,
            overflow: 'truncate',
          },
          upperLabel: {
            show: true,
            height: 38,
            color: upperLabelColor,
            backgroundColor: upperLabelBackground,
            borderColor: upperLabelBorder,
            borderWidth: 1,
            padding: [8, 10],
            fontWeight: 900,
            fontSize: 16,
          },
          itemStyle: {
            borderColor: itemBorder,
            borderWidth: 2,
            gapWidth: 2,
          },
          levels: [
            {
              colorSaturation: [0.22, 0.58],
              itemStyle: {
                borderColor: levelBorder,
                borderWidth: 3,
                gapWidth: 4,
              },
              upperLabel: {
                show: true,
                height: 42,
                color: upperLabelColor,
                backgroundColor: upperLabelBackground,
                borderColor: upperLabelBorder,
                borderWidth: 1,
                padding: [8, 10],
                fontWeight: 900,
                fontSize: 18,
              },
            },
            {
              colorSaturation: [0.28, 0.68],
              itemStyle: {
                borderColor: 'rgba(255,255,255,0.88)',
                borderWidth: 2,
                gapWidth: 2,
              },
              label: {
                show: true,
                color: labelColor,
                fontWeight: 800,
                fontSize: 16,
                lineHeight: 24,
              },
            },
          ],
        },
      ],
    },
    true
  )
}

function buildTooltip(node) {
  if (!node) return ''
  const name = node.name || '-'
  const metric = node.metricLabel ? `<div class="treemap-tooltip-row"><span>近 1 日報酬</span><strong>${node.metricLabel}</strong></div>` : ''
  const value = node.valueLabel ? `<div class="treemap-tooltip-row"><span>板塊權重</span><strong>${node.valueLabel}</strong></div>` : ''
  const detail = node.detail ? `<div class="treemap-tooltip-row"><span>觀察重點</span><strong>${node.detail}</strong></div>` : ''
  return `
    <div class="treemap-tooltip">
      <div class="treemap-tooltip-title">${name}</div>
      ${metric}
      ${value}
      ${detail}
    </div>
  `
}

function resizeChart() {
  chartInstance?.resize()
}
</script>

<style scoped>
:deep(.treemap-tooltip) {
  display: grid;
  gap: 6px;
  min-width: 180px;
}

:deep(.treemap-tooltip-title) {
  font-size: 14px;
  font-weight: 900;
  color: #f8fafc;
}

:deep(.treemap-tooltip-row) {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  font-size: 12px;
  color: #cbd5e1;
}

:deep(.treemap-tooltip-row strong) {
  color: #f8fafc;
  font-weight: 800;
}
</style>
