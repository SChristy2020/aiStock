import { computed, ref } from 'vue'

const STORAGE_KEY = 'aistock-theme'
const theme = ref('light')

let initialized = false

function resolveInitialTheme() {
  if (typeof window === 'undefined') return 'light'

  const savedTheme = window.localStorage.getItem(STORAGE_KEY)
  if (savedTheme === 'dark' || savedTheme === 'light') {
    return savedTheme
  }

  return window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'
}

function applyTheme(nextTheme) {
  if (typeof document !== 'undefined') {
    document.documentElement.dataset.theme = nextTheme
  }

  if (typeof window !== 'undefined') {
    window.localStorage.setItem(STORAGE_KEY, nextTheme)
  }
}

export function initTheme() {
  if (initialized) return

  const initialTheme = resolveInitialTheme()
  theme.value = initialTheme
  applyTheme(initialTheme)
  initialized = true
}

export function useTheme() {
  const setTheme = (nextTheme) => {
    theme.value = nextTheme
    applyTheme(nextTheme)
  }

  const toggleTheme = () => {
    setTheme(theme.value === 'dark' ? 'light' : 'dark')
  }

  return {
    theme,
    isDark: computed(() => theme.value === 'dark'),
    setTheme,
    toggleTheme,
  }
}
