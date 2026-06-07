<template>
  <aside :class="asideClass">
    <div class="flex h-full min-h-0 flex-col p-5 max-xl:h-auto">
      <RouterLink class="sidebar-brand inline-flex items-center gap-3 no-underline" to="/">
        <span class="sidebar-brand__badge grid size-10 place-items-center rounded-lg border text-sm font-black">AI</span>
        <span>
          <strong class="block text-lg font-black">AI 台股助手</strong>
          <span class="sidebar-brand__subtitle text-xs font-bold uppercase tracking-[.16em]">Market OS</span>
        </span>
      </RouterLink>

      <nav class="mt-7 grid flex-1 content-start gap-5 overflow-y-auto pr-1 [scrollbar-width:thin] max-xl:grid-cols-2 max-xl:overflow-visible max-xl:pr-0 max-md:grid-cols-1" aria-label="網站導覽">
        <section v-for="section in sections" :key="section.title" class="grid gap-2">
          <p class="sidebar-section-title m-0 text-[11px] font-black uppercase tracking-[.18em]">{{ section.title }}</p>
          <div class="grid gap-1">
            <button
              v-for="item in section.items"
              :key="item.label"
              class="sidebar-nav-button flex min-h-10 w-full items-center justify-between gap-3 rounded-lg border px-3 py-2 text-left text-sm font-bold transition"
              :class="isActive(item) ? 'sidebar-nav-button--active' : 'sidebar-nav-button--idle'"
              type="button"
              @click="handleItem(item)"
            >
              <span>{{ item.label }}</span>
              <span v-if="item.badge" class="sidebar-nav-badge rounded-md border px-1.5 py-0.5 text-[10px] font-black">{{ item.badge }}</span>
            </button>
          </div>
        </section>
        <section class="grid gap-2">
          <p class="m-0 text-[11px] font-black uppercase tracking-[.18em] text-cyan-200/80">AI 助理</p>
          <button
            class="sidebar-nav-button sidebar-nav-button--active flex min-h-10 w-full items-center justify-between gap-3 rounded-lg border px-3 py-2 text-left text-sm font-bold transition"
            type="button"
            @click="goToAssistant"
          >
            <span>AI 助理</span>
            <span class="sidebar-nav-badge rounded-md border px-1.5 py-0.5 text-[10px] font-black">AI</span>
          </button>
        </section>
      </nav>

      <div class="mt-5 border-t border-white/10 pt-5">
        <button class="theme-switch" type="button" :aria-pressed="isDark" @click="toggleTheme">
          <span class="theme-switch__meta">
            <span class="theme-switch__label">顯示模式</span>
            <strong class="theme-switch__value">{{ isDark ? '黑暗模式' : '明亮模式' }}</strong>
          </span>
          <span class="theme-switch__track" :class="{ 'theme-switch__track--dark': isDark }">
            <span class="theme-switch__thumb" :class="{ 'theme-switch__thumb--dark': isDark }"></span>
          </span>
        </button>
      </div>
    </div>
  </aside>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useTheme } from '../composables/useTheme'

const props = defineProps({
  embedded: {
    type: Boolean,
    default: false,
  },
})

const route = useRoute()
const router = useRouter()
const { isDark, toggleTheme } = useTheme()

const asideClass = computed(() => {
  if (props.embedded) {
    return 'app-sidebar-shell h-full w-full border-r'
  }
  return 'app-sidebar-shell fixed inset-y-0 left-0 z-40 w-[300px] border-r max-xl:relative max-xl:inset-auto max-xl:w-auto max-xl:border-b max-xl:border-r-0'
})

const sections = [
  {
    title: '主頁面',
    items: [
      { label: 'Dashboard 首頁', to: '/' },
      { label: '個股詳情', action: 'open-command-palette', badge: 'Ctrl K' },
      { label: 'Sector / Topic 類股題材', to: '/sectors' },
    ],
  },
  {
    title: '個人頁面',
    items: [
      { label: 'Watchlist 自選股', to: '/watchlist' },
      { label: 'News / Insights 新聞觀察', to: '/news' },
      { label: 'Settings 使用者設定', to: '/settings' },
    ],
  },
]

function openCommandPalette() {
  window.dispatchEvent(new CustomEvent('open-stock-command-palette'))
}

function handleItem(item) {
  if (item.action === 'open-command-palette') {
    openCommandPalette()
    return
  }
  if (item.to) {
    router.push(item.to)
    return
  }
}

function goToAssistant() {
  router.push({ name: 'chat' })
}

function isActive(item) {
  if (!item.to) return false
  if (typeof item.to === 'string') {
    if (item.to === '/') return route.path === '/'
    return route.path === item.to || route.path.startsWith(`${item.to}/`)
  }
  return route.path === item.to.path
}
</script>

<style scoped>
.sidebar-brand,
.sidebar-brand__badge,
.sidebar-brand__subtitle,
.sidebar-section-title,
.sidebar-nav-button,
.sidebar-nav-badge {
  transition: background-color 180ms ease, border-color 180ms ease, color 180ms ease;
}

:global([data-theme="dark"] .sidebar-brand) {
  color: #f8fafc;
}

:global([data-theme="light"] .sidebar-brand) {
  color: #0f172a;
}

.sidebar-brand__badge {
  border-color: rgba(103, 232, 249, 0.28);
  background: rgba(103, 232, 249, 0.12);
  color: #cffafe;
}

:global([data-theme="light"] .sidebar-brand__badge) {
  border-color: rgba(14, 116, 144, 0.18);
  background: rgba(14, 116, 144, 0.08);
  color: #0f766e;
}

.sidebar-brand__subtitle {
  color: #94a3b8;
}

:global([data-theme="light"] .sidebar-brand__subtitle) {
  color: #64748b;
}

.sidebar-section-title {
  color: rgba(165, 243, 252, 0.88);
}

:global([data-theme="light"] .sidebar-section-title) {
  color: #0f766e;
}

.sidebar-nav-button--active {
  border-color: rgba(103, 232, 249, 0.25);
  background: rgba(103, 232, 249, 0.1);
  color: #f8fafc;
}

.sidebar-nav-button--idle {
  border-color: transparent;
  color: #94a3b8;
}

.sidebar-nav-button--idle:hover {
  border-color: rgba(103, 232, 249, 0.22);
  background: rgba(255, 255, 255, 0.06);
  color: #f8fafc;
}

:global([data-theme="light"] .sidebar-nav-button--active) {
  border-color: rgba(14, 116, 144, 0.14);
  background: rgba(14, 116, 144, 0.08);
  color: #0f172a;
}

:global([data-theme="light"] .sidebar-nav-button--idle) {
  color: #475569;
}

:global([data-theme="light"] .sidebar-nav-button--idle:hover) {
  border-color: rgba(14, 116, 144, 0.16);
  background: rgba(14, 116, 144, 0.05);
  color: #0f172a;
}

.sidebar-nav-badge {
  border-color: rgba(103, 232, 249, 0.25);
  background: rgba(103, 232, 249, 0.1);
  color: #cffafe;
}

:global([data-theme="light"] .sidebar-nav-badge) {
  border-color: rgba(14, 116, 144, 0.16);
  background: rgba(14, 116, 144, 0.08);
  color: #155e75;
}
</style>
