import { requestJson } from '../../../lib/api/client'

export async function createChat(payload) {
  return requestJson('/api/ai/chat', {
    method: 'POST',
    body: JSON.stringify(payload),
  })
}

export async function fetchStockContext(symbol, { userId = 'demo-user' } = {}) {
  const query = new URLSearchParams()
  if (userId) query.set('userId', userId)
  const suffix = query.toString() ? `?${query.toString()}` : ''
  return requestJson(`/api/stocks/${encodeURIComponent(symbol)}/context${suffix}`)
}
