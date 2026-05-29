<template>
  <div class="mb-5 flex items-end justify-between gap-5 max-sm:block">
    <div>
      <p class="m-0 text-[13px] font-extrabold uppercase text-cyan-300">{{ eyebrow }}</p>
      <h2 class="mt-1 text-3xl font-black text-inherit">{{ title }}</h2>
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
