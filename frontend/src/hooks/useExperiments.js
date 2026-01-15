import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { apiClient } from '../api/client'

export function useExperimentHistory(limit = 20) {
  return useQuery({
    queryKey: ['experiments', 'history', limit],
    queryFn: () => apiClient.get(`/experiments/history?limit=${limit}`).then(r => r.data),
    staleTime: 30000
  })
}

export function useExperiment(jobId) {
  return useQuery({
    queryKey: ['experiments', jobId],
    queryFn: () => apiClient.get(`/experiments/${jobId}`).then(r => r.data),
    enabled: !!jobId
  })
}

export function useRunExperiment() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: (config) => apiClient.post('/experiments/run', config).then(r => r.data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['experiments', 'history'] })
    }
  })
}

export function useExperimentMetrics(jobId) {
  return useQuery({
    queryKey: ['metrics', jobId],
    queryFn: () => apiClient.get(`/results/metrics/${jobId}`).then(r => r.data),
    enabled: !!jobId
  })
}

export function useExperimentConvergence(jobId, functionName, dimension) {
  return useQuery({
    queryKey: ['convergence', jobId, functionName, dimension],
    queryFn: () => {
      let url = `/results/convergence/${jobId}`
      const params = []
      if (functionName) params.push(`function_name=${functionName}`)
      if (dimension) params.push(`dimension=${dimension}`)
      if (params.length) url += `?${params.join('&')}`
      return apiClient.get(url).then(r => r.data)
    },
    enabled: !!jobId
  })
}

export function useExperimentComparison(jobId) {
  return useQuery({
    queryKey: ['comparison', jobId],
    queryFn: () => apiClient.get(`/results/comparison/${jobId}`).then(r => r.data),
    enabled: !!jobId
  })
}

export default {
  useExperimentHistory,
  useExperiment,
  useRunExperiment,
  useExperimentMetrics,
  useExperimentConvergence,
  useExperimentComparison
}
