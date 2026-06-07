export function createUserMessage(text) {
  return { id: `m${Date.now()}${Math.random()}`, role: 'user', text }
}

export function createAssistantMessage(text, context = null) {
  return { id: `m${Date.now()}${Math.random()}`, role: 'assistant', text, context }
}
