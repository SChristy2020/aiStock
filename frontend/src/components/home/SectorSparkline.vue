<template>
  <div>
    <svg class="h-24 w-full overflow-visible" viewBox="0 0 180 82" role="img" aria-label="類股今日走勢">
      <line x1="8" x2="172" :y1="zeroY" :y2="zeroY" stroke="#94a3b8" stroke-dasharray="6 5" stroke-width="1.5" opacity="0.75" />
      <polyline
        v-if="positivePath"
        :points="positivePath"
        fill="none"
        stroke="#ef4444"
        stroke-linecap="round"
        stroke-linejoin="round"
        stroke-width="2.2"
      />
      <polyline
        v-if="negativePath"
        :points="negativePath"
        fill="none"
        stroke="#64b96a"
        stroke-linecap="round"
        stroke-linejoin="round"
        stroke-width="2.2"
      />
    </svg>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  points: {
    type: Array,
    default: () => [],
  },
})

const values = computed(() => props.points.map((point) => Number(point.value)).filter(Number.isFinite))
const range = computed(() => {
  const allValues = [...values.value, 0]
  const min = Math.min(...allValues)
  const max = Math.max(...allValues)
  const padding = Math.max((max - min) * 0.16, 0.35)
  return { min: min - padding, max: max + padding }
})

const plottedPoints = computed(() => {
  const count = Math.max(props.points.length - 1, 1)
  return props.points
    .map((point, index) => {
      const value = Number(point.value)
      if (!Number.isFinite(value)) return null
      return {
        value,
        x: 8 + (index / count) * 164,
        y: scaleY(value),
      }
    })
    .filter(Boolean)
})

const zeroY = computed(() => scaleY(0))
const positivePath = computed(() => buildPath((point) => point.value >= 0))
const negativePath = computed(() => buildPath((point) => point.value < 0))

function buildPath(predicate) {
  const chunks = []
  let chunk = []
  for (const point of plottedPoints.value) {
    if (predicate(point)) {
      chunk.push(`${point.x.toFixed(2)},${point.y.toFixed(2)}`)
    } else {
      if (chunk.length) chunks.push(chunk.join(' '))
      chunk = []
    }
  }
  if (chunk.length) chunks.push(chunk.join(' '))
  return chunks.join(' ')
}

function scaleY(value) {
  const height = 58
  const top = 12
  const valueRange = range.value.max - range.value.min || 1
  return top + (1 - (value - range.value.min) / valueRange) * height
}
</script>
