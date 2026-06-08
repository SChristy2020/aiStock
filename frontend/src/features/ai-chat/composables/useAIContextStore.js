import { reactive, readonly } from 'vue'
import { buildChatRouteLocation } from '../mappers/chatContextMapper'

function createDefaultState() {
  return {
    currentPage: null,
    currentStock: null,
    currentSector: null,
    currentTopic: null,
    currentNews: null,
    selectedWatchlist: null,
    userPreferences: null,
    recentPrompt: '',
    routeContext: null,
    entityContext: null,
    userContext: {
      selectedSymbols: [],
      selectedFilters: [],
      selectedNewsIds: [],
      watchlistIds: [],
    },
    openedFrom: null,
  }
}

const state = reactive(createDefaultState())

function normalizeArray(value) {
  if (!value) return []
  return Array.isArray(value) ? value.filter(Boolean) : [value].filter(Boolean)
}

function setCurrentPage(page) {
  state.currentPage = page || null
}

function setCurrentStock(stock) {
  state.currentStock = stock || null
}

function setCurrentSector(sectorName) {
  state.currentSector = sectorName || null
}

function setCurrentTopic(topicName) {
  state.currentTopic = topicName || null
}

function setCurrentNews(newsId) {
  state.currentNews = newsId || null
}

function setSelectedWatchlist(watchlistId) {
  state.selectedWatchlist = watchlistId || null
}

function setUserPreferences(preferences) {
  state.userPreferences = preferences || null
}

function setRecentPrompt(prompt) {
  state.recentPrompt = prompt || ''
}

function clearAIContext() {
  const next = createDefaultState()
  Object.assign(state, next)
}

function syncFromRouteContext(context, question = '') {
  if (!context) {
    if (question) setRecentPrompt(question)
    return
  }

  const pageContext = context.pageContext || null
  const uiContext = context.uiContext || {}

  state.routeContext = {
    pageContext,
    uiContext: {
      selectedSymbols: normalizeArray(uiContext.selectedSymbols),
      selectedFilters: normalizeArray(uiContext.selectedFilters),
      selectedNewsIds: normalizeArray(uiContext.selectedNewsIds),
    },
  }
  state.userContext = {
    selectedSymbols: state.routeContext.uiContext.selectedSymbols,
    selectedFilters: state.routeContext.uiContext.selectedFilters,
    selectedNewsIds: state.routeContext.uiContext.selectedNewsIds,
    watchlistIds: state.userContext.watchlistIds,
  }

  state.currentPage = pageContext?.pageType || state.currentPage
  if (pageContext?.entityType === 'stock' || pageContext?.pageType === 'stock') {
    state.currentStock = pageContext?.entityId || state.currentStock
  }
  if (pageContext?.entityType === 'sector' || pageContext?.pageType === 'sector') {
    state.currentSector = pageContext?.entityId || state.currentSector
  }
  if (pageContext?.entityType === 'topic' || pageContext?.pageType === 'topic') {
    state.currentTopic = pageContext?.entityId || state.currentTopic
  }
  if (pageContext?.entityType === 'article' || pageContext?.pageType === 'news') {
    state.currentNews = pageContext?.entityId || state.currentNews
  }
  if (question) setRecentPrompt(question)
}

function openAIChatWithContext(router, options = {}) {
  const {
    question = '',
    pageType = null,
    entityType = null,
    entityId = null,
    sourceView = null,
    selectedSymbols = [],
    selectedFilters = [],
    selectedNewsIds = [],
    watchlistIds = [],
    entityContext = null,
    currentStock = null,
    currentSector = null,
    currentTopic = null,
    currentNews = null,
    selectedWatchlist = null,
    userPreferences = null,
  } = options

  const normalizedUserContext = {
    selectedSymbols: normalizeArray(selectedSymbols),
    selectedFilters: normalizeArray(selectedFilters),
    selectedNewsIds: normalizeArray(selectedNewsIds),
    watchlistIds: normalizeArray(watchlistIds),
  }

  state.routeContext = {
    pageContext: pageType || entityType || entityId || sourceView
      ? { pageType, entityType, entityId, sourceView }
      : null,
    uiContext: {
      selectedSymbols: normalizedUserContext.selectedSymbols,
      selectedFilters: normalizedUserContext.selectedFilters,
      selectedNewsIds: normalizedUserContext.selectedNewsIds,
    },
  }
  state.entityContext = entityContext
  state.userContext = normalizedUserContext
  state.openedFrom = sourceView || null

  setCurrentPage(pageType)
  setCurrentStock(currentStock || entityContext?.symbol || (entityType === 'stock' ? entityId : normalizedUserContext.selectedSymbols[0] || null))
  setCurrentSector(currentSector || (entityType === 'sector' ? entityId : null))
  setCurrentTopic(currentTopic || (entityType === 'topic' ? entityId : null))
  setCurrentNews(currentNews || (pageType === 'news' || entityType === 'article' ? entityId : null))
  setSelectedWatchlist(selectedWatchlist || normalizedUserContext.watchlistIds[0] || (pageType === 'watchlist' ? entityId : null))
  if (userPreferences) setUserPreferences(userPreferences)
  setRecentPrompt(question)

  router.push(buildChatRouteLocation({
    question,
    pageType,
    entityType,
    entityId,
    sourceView,
    selectedSymbols: normalizedUserContext.selectedSymbols,
    selectedFilters: normalizedUserContext.selectedFilters,
    selectedNewsIds: normalizedUserContext.selectedNewsIds,
  }))
}

function buildRequestContext(fallback = {}) {
  const fallbackUserContext = fallback.userContext || {}

  return {
    pageContext: state.routeContext?.pageContext || fallback.pageContext || null,
    entityContext: state.entityContext || fallback.entityContext || null,
    userContext: {
      selectedSymbols: state.userContext.selectedSymbols.length ? state.userContext.selectedSymbols : normalizeArray(fallbackUserContext.selectedSymbols),
      selectedFilters: state.userContext.selectedFilters.length ? state.userContext.selectedFilters : normalizeArray(fallbackUserContext.selectedFilters),
      selectedNewsIds: state.userContext.selectedNewsIds.length ? state.userContext.selectedNewsIds : normalizeArray(fallbackUserContext.selectedNewsIds),
      watchlistIds: state.userContext.watchlistIds.length ? state.userContext.watchlistIds : normalizeArray(fallbackUserContext.watchlistIds),
    },
  }
}

export function useAIContextStore() {
  return {
    state: readonly(state),
    setCurrentPage,
    setCurrentStock,
    setCurrentSector,
    setCurrentTopic,
    setCurrentNews,
    setSelectedWatchlist,
    setUserPreferences,
    setRecentPrompt,
    openAIChatWithContext,
    syncFromRouteContext,
    buildRequestContext,
    clearAIContext,
  }
}
