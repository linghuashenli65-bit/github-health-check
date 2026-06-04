import { useQuery } from '@tanstack/react-query'
import { api } from '../services/api'

export function useAnalysis(taskId: string | undefined) {
  return useQuery({
    queryKey: ['analysis', taskId],
    queryFn: () => api.getAnalysis(taskId!),
    enabled: !!taskId,
    retry: false,
  })
}
