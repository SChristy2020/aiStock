export function createChatRequestShape() {
  return {
    question: '',
    message: '',
    sessionId: null,
    userId: null,
    symbol: null,
    pageContext: null,
    entityContext: null,
    userContext: null,
  }
}

export function createChatResponseShape() {
  return {
    intent: null,
    answer: '',
    cards: [],
    sections: [],
    followUpQuestions: [],
    followUps: [],
    sources: [],
    dataTime: '',
    dataTimestamp: '',
    disclaimer: '',
    usedContext: null,
  }
}
