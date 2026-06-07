import { computed } from 'vue'
import { parseChatRouteQuery } from '../mappers/chatContextMapper'

export function useChatContext(route) {
  const routePayload = computed(() => parseChatRouteQuery(route.query))
  const initialQuestion = computed(() => routePayload.value.question)
  const initialContext = computed(() => routePayload.value.context)

  return {
    routePayload,
    initialQuestion,
    initialContext,
  }
}
