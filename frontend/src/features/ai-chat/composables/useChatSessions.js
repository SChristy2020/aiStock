import { computed, ref } from 'vue'

export function useChatSessions(initialSessions = []) {
  const sessions = ref(initialSessions)
  const activeSessionId = ref(initialSessions[0]?.id || 'new')
  const sessionFilter = ref('')

  const filteredSessions = computed(() => {
    const keyword = sessionFilter.value.trim().toLowerCase()
    if (!keyword) return sessions.value
    return sessions.value.filter((session) => {
      return (
        session.title.toLowerCase().includes(keyword) ||
        session.relatedSymbols?.some((symbol) => symbol.toLowerCase().includes(keyword))
      )
    })
  })

  return {
    sessions,
    activeSessionId,
    sessionFilter,
    filteredSessions,
  }
}
