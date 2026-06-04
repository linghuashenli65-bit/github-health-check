import { useQuery } from '@tanstack/react-query'
import { api } from '../services/api'

export function useAIReview(taskId: string | undefined) {
  return useQuery({
    queryKey: ['ai-review', taskId],
    queryFn: () => api.getAIReview(taskId!),
    enabled: !!taskId,
    retry: false,
  })
}
