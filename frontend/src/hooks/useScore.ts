import { useQuery } from '@tanstack/react-query'
import { api } from '../services/api'

export function useScore(taskId: string | undefined) {
  return useQuery({
    queryKey: ['score', taskId],
    queryFn: () => api.getScore(taskId!),
    enabled: !!taskId,
    retry: false,
  })
}
