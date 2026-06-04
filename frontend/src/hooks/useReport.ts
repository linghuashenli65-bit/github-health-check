import { useQuery } from '@tanstack/react-query'
import { api } from '../services/api'

export function useReport(taskId: string | undefined) {
  return useQuery({
    queryKey: ['report', taskId],
    queryFn: () => api.getReport(taskId!),
    enabled: !!taskId,
    retry: false,
  })
}
