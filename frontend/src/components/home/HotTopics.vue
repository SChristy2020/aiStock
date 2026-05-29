<template>
  <section id="topics" class="mx-auto w-[min(1180px,calc(100%_-_32px))] pb-16 pt-14 text-slate-100">
    <SectionHeader eyebrow="Hot Themes" title="近期熱門話題" />
    <div class="grid grid-cols-7 gap-2.5 max-lg:grid-cols-3 max-sm:grid-cols-1">
      <button
        v-for="topic in topics"
        :key="topic"
        class="min-h-20 rounded-lg border border-cyan-100/15 bg-slate-950/80 p-3 font-extrabold text-slate-100 shadow-[inset_0_0_24px_rgba(103,232,249,0.05)] transition hover:border-cyan-300/40 hover:bg-cyan-300/10"
        type="button"
        @click="$emit('ask-topic', topic)"
      >
        {{ topic }}
      </button>
    </div>
  </section>
</template>

<script setup>
import SectionHeader from './SectionHeader.vue'

defineProps({
  topics: {
    type: Array,
    required: true,
  },
})

defineEmits(['ask-topic'])
</script>
