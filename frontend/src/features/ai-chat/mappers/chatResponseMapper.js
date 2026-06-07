export function normalizeChatResponse(payload = {}) {
  return {
    answer: payload.answer || '',
    sections: Array.isArray(payload.sections) ? payload.sections : [],
    followUps: Array.isArray(payload.followUps) ? payload.followUps : [],
    sources: Array.isArray(payload.sources) ? payload.sources : [],
    dataTimestamp: payload.dataTimestamp || '',
    usedContext: payload.usedContext || null,
  }
}
