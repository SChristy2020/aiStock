import { requestJson } from '../../../lib/api/client'

export async function createChat(payload) {
  return requestJson('/api/ai/chat', {
    method: 'POST',
    body: JSON.stringify(payload),
  })
}
