function normalizeArray(value) {
  if (!value) return []
  return Array.isArray(value) ? value.filter(Boolean) : [value].filter(Boolean)
}

export function buildChatPayload({
  question = '',
  sessionId = null,
  pageContext = null,
  entityContext = null,
  userContext = null,
} = {}) {
  return {
    question,
    sessionId,
    pageContext,
    entityContext,
    userContext,
  }
}

export function buildChatRouteLocation({
  question = '',
  pageType = null,
  entityType = null,
  entityId = null,
  sourceView = null,
  selectedSymbols = [],
  selectedFilters = [],
  selectedNewsIds = [],
} = {}) {
  const query = {}

  if (question) query.q = question

  const context = {
    pageContext: pageType || entityType || entityId || sourceView
      ? { pageType, entityType, entityId, sourceView }
      : null,
    uiContext: {
      selectedSymbols: normalizeArray(selectedSymbols),
      selectedFilters: normalizeArray(selectedFilters),
      selectedNewsIds: normalizeArray(selectedNewsIds),
    },
  }

  if (context.pageContext || context.uiContext.selectedSymbols.length || context.uiContext.selectedFilters.length || context.uiContext.selectedNewsIds.length) {
    query.ctx = encodeURIComponent(JSON.stringify(context))
  }

  return { name: 'chat', query }
}

export function parseChatRouteQuery(query = {}) {
  const question = typeof query.q === 'string' ? query.q.trim() : ''
  const rawContext = typeof query.ctx === 'string' ? query.ctx : ''

  if (!rawContext) return { question, context: null }

  try {
    return {
      question,
      context: JSON.parse(decodeURIComponent(rawContext)),
    }
  } catch {
    return { question, context: null }
  }
}
