<template>
  <div class="mb-6 flex items-end justify-between gap-5 max-sm:block">
    <div>
      <p class="m-0 text-lg font-black uppercase text-cyan-300">{{ eyebrow }}</p>
      <h2 class="mt-2 text-4xl font-black text-inherit max-sm:text-3xl">{{ title }}</h2>
    </div>
  </div>
</template>

<script setup>
defineProps({
  eyebrow: {
    type: String,
    required: true,
  },
  title: {
    type: String,
    required: true,
  },
})
</script>
