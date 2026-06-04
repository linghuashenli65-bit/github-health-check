import { useQuery } from '@tanstack/react-query'
import { api } from '../services/api'

export function useRepository(taskId: string | undefined) {
  return useQuery({
    queryKey: ['repository', taskId],
    queryFn: () => api.getRepository(taskId!),
    enabled: !!taskId,
    retry: false,
  })
}
