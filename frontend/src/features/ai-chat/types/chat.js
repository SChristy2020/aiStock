export function createChatRequestShape() {
  return {
    question: '',
    sessionId: null,
    pageContext: null,
    entityContext: null,
    userContext: null,
  }
}

export function createChatResponseShape() {
  return {
    answer: '',
    sections: [],
    followUps: [],
    sources: [],
    dataTimestamp: '',
    usedContext: null,
  }
}
