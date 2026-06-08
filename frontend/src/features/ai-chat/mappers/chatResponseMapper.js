export function normalizeChatResponse(payload = {}) {
  return {
    intent: payload.intent || null,
    answer: payload.answer || '',
    cards: Array.isArray(payload.cards) ? payload.cards : [],
    sections: Array.isArray(payload.sections) ? payload.sections : (Array.isArray(payload.cards) ? payload.cards : []),
    followUps: Array.isArray(payload.followUps) ? payload.followUps : (Array.isArray(payload.followUpQuestions) ? payload.followUpQuestions : []),
    followUpQuestions: Array.isArray(payload.followUpQuestions) ? payload.followUpQuestions : (Array.isArray(payload.followUps) ? payload.followUps : []),
    sources: Array.isArray(payload.sources) ? payload.sources : [],
    dataTime: payload.dataTime || payload.dataTimestamp || '',
    dataTimestamp: payload.dataTimestamp || payload.dataTime || '',
    disclaimer: payload.disclaimer || '',
    usedContext: payload.usedContext || null,
  }
}
