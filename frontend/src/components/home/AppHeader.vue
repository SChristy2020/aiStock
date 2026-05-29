<template>
  <header class="mx-auto flex w-[min(1180px,calc(100%_-_32px))] items-center justify-between py-5 text-white max-sm:flex-col max-sm:items-start max-sm:gap-4">
    <RouterLink class="inline-flex items-center gap-3 font-extrabold text-white no-underline" to="/">
      <span class="grid size-10 place-items-center rounded-lg border border-cyan-200/30 bg-cyan-300/10 text-cyan-300 shadow-[inset_0_0_18px_rgba(103,232,249,0.12)]">
        AI
      </span>
      <span>台股智能站</span>
    </RouterLink>
    <nav class="flex gap-2 text-[15px] max-sm:w-full max-sm:overflow-x-auto" aria-label="主要導覽">
      <a
        v-for="item in navItems"
        :key="item.href"
        :href="item.href"
        class="rounded-lg border border-transparent px-3 py-2 text-slate-200/80 no-underline transition hover:border-cyan-100/20 hover:bg-white/5 hover:text-white"
      >
        {{ item.label }}
      </a>
    </nav>
  </header>
</template>

<script setup>
const navItems = [
  { href: '#market', label: '大盤' },
  { href: '#sectors', label: '類股' },
  { href: '#rankings', label: '排行' },
  { href: '#topics', label: '主題' },
]
</script>
