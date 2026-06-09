function normalizeAnswer(answer) {
  if (typeof answer === 'string') {
    return {
      lead: answer,
      highlights: [],
      summaryLines: [],
    }
  }

  if (!answer || typeof answer !== 'object') {
    return {
      lead: '',
      highlights: [],
      summaryLines: [],
    }
  }

  return {
    lead: typeof answer.lead === 'string' ? answer.lead : '',
    highlights: Array.isArray(answer.highlights)
      ? answer.highlights
        .filter((item) => item && typeof item === 'object')
        .map((item) => ({
          label: String(item.label || '').trim(),
          value: String(item.value || '').trim(),
          tone: String(item.tone || 'neutral').trim() || 'neutral',
        }))
        .filter((item) => item.label && item.value)
      : [],
    summaryLines: Array.isArray(answer.summaryLines)
      ? answer.summaryLines.map((item) => String(item || '').trim()).filter(Boolean)
      : [],
  }
}

export function normalizeChatResponse(payload = {}) {
  return {
    intent: payload.intent || null,
    answer: normalizeAnswer(payload.answer),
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
