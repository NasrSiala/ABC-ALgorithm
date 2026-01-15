import React, { useEffect } from 'react'
import { useParams, Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { motion } from 'framer-motion'
import { apiClient } from '../api/client'
import ConvergencePlot from '../components/ConvergencePlot'
import ComparisonChart from '../components/ComparisonChart'
import ResultsTable from '../components/ResultsTable'

function Results() {
  const { jobId } = useParams()

  const { data: job, isLoading: jobLoading, error: jobError } = useQuery({
    queryKey: ['job', jobId],
    queryFn: async () => {
      const res = await apiClient.get(`/jobs/${jobId}`)
      console.log('Job data:', res.data)
      return res.data
    },
    retry: 2,
    refetchInterval: (query) => {
      const data = query.state.data
      return data?.status === 'running' ? 2000 : false
    }
  })

  const isCompleted = job?.status === 'completed'

  const { data: metrics, isPending: metricsPending, isLoading: metricsLoading, error: metricsError } = useQuery({
    queryKey: ['metrics', jobId],
    queryFn: async () => {
      const res = await apiClient.get(`/results/metrics/${jobId}`)
      console.log('Metrics data:', res.data)
      return res.data
    },
    enabled: isCompleted,
    retry: 2
  })

  const { data: convergence, isPending: convergencePending, isLoading: convergenceLoading, error: convergenceError } = useQuery({
    queryKey: ['convergence', jobId],
    queryFn: async () => {
      const res = await apiClient.get(`/results/convergence/${jobId}`)
      console.log('Convergence data:', res.data)
      return res.data
    },
    enabled: isCompleted,
    retry: 2
  })

  const { data: comparison } = useQuery({
    queryKey: ['comparison', jobId],
    queryFn: async () => {
      const res = await apiClient.get(`/results/comparison/${jobId}`)
      console.log('Comparison data:', res.data)
      return res.data
    },
    enabled: isCompleted,
    retry: 2
  })

  useEffect(() => {
    console.log('Current state:', { job, metrics, convergence, comparison, isCompleted })
  }, [job, metrics, convergence, comparison, isCompleted])

  const handleExport = async (format) => {
    try {
      const response = await apiClient.post(`/results/export/${jobId}?format=${format}`, {}, {
        responseType: 'blob'
      })
      const url = window.URL.createObjectURL(new Blob([response.data]))
      const link = document.createElement('a')
      link.href = url
      link.download = `${jobId}_results.${format}`
      link.click()
    } catch (err) {
      console.error('Export failed:', err)
    }
  }

  if (jobLoading) {
    return (
      <motion.div className="text-center py-12" initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
        <motion.div animate={{ rotate: 360 }} transition={{ duration: 1, repeat: Infinity, ease: "linear" }} className="text-5xl inline-block">🔄</motion.div>
        <p className="mt-4 text-gray-600 dark:text-gray-400">Loading experiment...</p>
      </motion.div>
    )
  }

  if (jobError || !job) {
    return (
      <motion.div className="text-center py-12" initial={{ opacity: 0, scale: 0.9 }} animate={{ opacity: 1, scale: 1 }}>
        <span className="text-5xl">🔍</span>
        <p className="text-xl text-gray-600 mt-4">Experiment not found</p>
        <Link to="/history" className="text-primary-600 hover:underline mt-4 block">Back to history</Link>
      </motion.div>
    )
  }

  if (job.status === 'running') {
    return (
      <motion.div className="card text-center py-12" initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}>
        <motion.span className="text-5xl block mb-4" animate={{ rotate: 360 }} transition={{ duration: 2, repeat: Infinity, ease: "linear" }}>⚙️</motion.span>
        <p className="text-xl mb-4">Experiment is <span className="font-bold text-blue-600">running</span></p>
        <div className="max-w-md mx-auto">
          <div className="w-full bg-gray-200 dark:bg-dark-900 rounded-full h-4 overflow-hidden">
            <motion.div className="bg-gradient-to-r from-blue-500 to-cyan-500 h-4 rounded-full" initial={{ width: 0 }} animate={{ width: `${job.progress || 0}%` }} />
          </div>
          <p className="mt-2 text-gray-600 dark:text-gray-400">{Math.round(job.progress || 0)}% complete</p>
        </div>
      </motion.div>
    )
  }

  if (job.status === 'failed') {
    return (
      <motion.div className="card text-center py-12" initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}>
        <span className="text-5xl block mb-4">❌</span>
        <p className="text-xl mb-4">Experiment <span className="font-bold text-red-600">failed</span></p>
        <p className="text-gray-600 dark:text-gray-400 mb-6">{job.error || 'An error occurred'}</p>
        <Link to="/run" className="btn btn-primary">Try Again</Link>
      </motion.div>
    )
  }

  if (job.status === 'pending') {
    return (
      <motion.div className="card text-center py-12" initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}>
        <span className="text-5xl block mb-4">⏳</span>
        <p className="text-xl mb-4">Experiment is <span className="font-bold text-yellow-600">pending</span></p>
        <p className="text-gray-600 dark:text-gray-400 mb-6">The experiment has not started yet. It will begin processing soon.</p>
        <Link to="/history" className="btn btn-secondary">Back to History</Link>
      </motion.div>
    )
  }

  if (job.status === 'cancelled') {
    return (
      <motion.div className="card text-center py-12" initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}>
        <span className="text-5xl block mb-4">🚫</span>
        <p className="text-xl mb-4">Experiment was <span className="font-bold text-gray-600">cancelled</span></p>
        <p className="text-gray-600 dark:text-gray-400 mb-6">This experiment was cancelled before completion.</p>
        <Link to="/run" className="btn btn-primary">Start New Experiment</Link>
      </motion.div>
    )
  }

  // Handle unexpected job status
  if (job.status !== 'completed') {
    return (
      <motion.div className="card text-center py-12" initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}>
        <span className="text-5xl block mb-4">❓</span>
        <p className="text-xl mb-4">Unknown status: <span className="font-bold">{job.status}</span></p>
        <p className="text-gray-600 dark:text-gray-400 mb-6">The experiment has an unexpected status.</p>
        <Link to="/history" className="btn btn-secondary">Back to History</Link>
      </motion.div>
    )
  }

  // Show loading while fetching results (use isPending for React Query v5 compatibility)
  const isLoadingResults = metricsPending || convergencePending
  if (isLoadingResults) {
    return (
      <motion.div className="text-center py-12" initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
        <motion.div animate={{ rotate: 360 }} transition={{ duration: 1, repeat: Infinity, ease: "linear" }} className="text-5xl inline-block">⏳</motion.div>
        <p className="mt-4 text-gray-600 dark:text-gray-400">Loading results...</p>
      </motion.div>
    )
  }

  const hasMetrics = Array.isArray(metrics) && metrics.length > 0
  const hasConvergence = Array.isArray(convergence) && convergence.length > 0

  return (
    <div className="space-y-8">
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
        <div>
          <h1 className="text-3xl font-bold mb-2 flex items-center gap-3">
            <span>📊</span> Experiment Results
          </h1>
          <code className="text-sm bg-gray-100 dark:bg-dark-800 px-3 py-1 rounded font-mono">{jobId}</code>
        </div>
        <div className="flex gap-2">
          <button onClick={() => handleExport('json')} className="btn btn-secondary flex items-center gap-2">
            <span>📄</span> JSON
          </button>
          <button onClick={() => handleExport('csv')} className="btn btn-secondary flex items-center gap-2">
            <span>📊</span> CSV
          </button>
        </div>
      </div>

      {/* Debug info */}
      <div className="card bg-blue-50 dark:bg-blue-900/20 p-4 text-sm">
        <p><strong>Debug Info:</strong></p>
        <p>Job Status: {job?.status || 'undefined'}</p>
        <p>isCompleted: {String(isCompleted)}</p>
        <p>Metrics count: {metrics?.length ?? 'undefined'}</p>
        <p>Convergence count: {convergence?.length ?? 'undefined'}</p>
        <p>Comparison count: {comparison?.length ?? 'undefined'}</p>
        <p>hasMetrics: {String(hasMetrics)}</p>
        <p>hasConvergence: {String(hasConvergence)}</p>
        {metricsError && <p className="text-red-500">Metrics Error: {metricsError.message}</p>}
        {convergenceError && <p className="text-red-500">Convergence Error: {convergenceError.message}</p>}
      </div>

      <div className="card">
        <h2 className="text-xl font-semibold mb-4 flex items-center gap-2">
          <span>📈</span> Convergence Analysis
        </h2>
        {hasConvergence ? (
          <ConvergencePlot data={convergence} />
        ) : (
          <div className="text-center py-8 text-gray-500">
            <p>No convergence data available</p>
            <p className="text-sm mt-2">Make sure "Save Convergence" is enabled when running experiments</p>
          </div>
        )}
      </div>

      <div className="card">
        <h2 className="text-xl font-semibold mb-4 flex items-center gap-2">
          <span>⚔️</span> Python vs C++ Comparison
        </h2>
        <ComparisonChart data={comparison || []} />
      </div>

      {hasMetrics && (
        <div className="card">
          <h2 className="text-xl font-semibold mb-4 flex items-center gap-2">
            <span>📋</span> Detailed Metrics
          </h2>
          <ResultsTable data={metrics} />
        </div>
      )}


    </div>
  )
}

export default Results
