import React, { useEffect, useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { motion, AnimatePresence } from 'framer-motion'
import { apiClient } from '../api/client'
import useWebSocket from '../hooks/useWebSocket'

function JobStatus({ jobId, onComplete }) {
  const [wsData, setWsData] = useState(null)

  const { data: status, refetch } = useQuery({
    queryKey: ['jobStatus', jobId],
    queryFn: () => apiClient.get(`/jobs/${jobId}`).then(r => r.data),
    refetchInterval: 2000
  })

  const { isConnected, lastMessage } = useWebSocket(`/ws/jobs/${jobId}`)

  useEffect(() => {
    if (lastMessage) {
      setWsData(lastMessage)
    }
  }, [lastMessage])

  useEffect(() => {
    if (status?.status === 'completed') {
      onComplete(jobId)
    }
  }, [status, jobId, onComplete])

  const currentStatus = wsData || status
  const progress = currentStatus?.progress || 0
  const currentRun = currentStatus?.current_run || 0
  const totalRuns = currentStatus?.total_runs || 0

  const formatTime = (seconds) => {
    if (!seconds) return '--'
    if (seconds < 60) return `${Math.round(seconds)}s`
    if (seconds < 3600) return `${Math.round(seconds / 60)}m ${Math.round(seconds % 60)}s`
    return `${Math.round(seconds / 3600)}h ${Math.round((seconds % 3600) / 60)}m`
  }

  const getStatusColor = () => {
    switch (currentStatus?.status) {
      case 'running': return 'from-blue-500 to-cyan-500'
      case 'completed': return 'from-green-500 to-emerald-500'
      case 'failed': return 'from-red-500 to-rose-500'
      default: return 'from-gray-400 to-gray-500'
    }
  }

  return (
    <motion.div 
      className="card overflow-hidden"
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
    >
      <div className="flex items-center justify-between mb-6">
        <h2 className="text-xl font-semibold flex items-center gap-2">
          <motion.span
            animate={{ rotate: currentStatus?.status === 'running' ? 360 : 0 }}
            transition={{ duration: 2, repeat: currentStatus?.status === 'running' ? Infinity : 0, ease: "linear" }}
          >
            ⚙️
          </motion.span>
          Experiment Progress
        </h2>
        <div className="flex items-center gap-2">
          <motion.span 
            className={`w-3 h-3 rounded-full bg-gradient-to-r ${getStatusColor()}`}
            animate={currentStatus?.status === 'running' ? { scale: [1, 1.2, 1] } : {}}
            transition={{ duration: 1, repeat: Infinity }}
          />
          <span className="capitalize font-medium">{currentStatus?.status || 'Pending'}</span>
          <AnimatePresence>
            {isConnected && (
              <motion.span 
                className="text-xs bg-green-100 text-green-700 px-2 py-1 rounded-full"
                initial={{ opacity: 0, scale: 0 }}
                animate={{ opacity: 1, scale: 1 }}
                exit={{ opacity: 0, scale: 0 }}
              >
                Live
              </motion.span>
            )}
          </AnimatePresence>
        </div>
      </div>

      <div className="space-y-6">
        <div>
          <div className="flex justify-between text-sm mb-2">
            <span className="text-gray-600 dark:text-gray-400">Progress</span>
            <motion.span 
              className="font-bold text-primary-600"
              key={progress}
              initial={{ scale: 1.2 }}
              animate={{ scale: 1 }}
            >
              {progress.toFixed(1)}%
            </motion.span>
          </div>
          <div className="w-full bg-gray-200 dark:bg-dark-900 rounded-full h-6 overflow-hidden relative">
            <motion.div
              className={`h-full rounded-full bg-gradient-to-r ${getStatusColor()} relative`}
              initial={{ width: 0 }}
              animate={{ width: `${progress}%` }}
              transition={{ duration: 0.5, ease: "easeOut" }}
            >
              <motion.div
                className="absolute inset-0 bg-white/20"
                animate={{ x: ['-100%', '100%'] }}
                transition={{ duration: 1.5, repeat: Infinity, ease: "linear" }}
                style={{ 
                  background: 'linear-gradient(90deg, transparent, rgba(255,255,255,0.3), transparent)',
                  display: currentStatus?.status === 'running' ? 'block' : 'none'
                }}
              />
            </motion.div>
          </div>
        </div>

        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          {[
            { label: 'Current Run', value: currentRun, icon: '🏃' },
            { label: 'Total Runs', value: totalRuns, icon: '🎯' },
            { label: 'Elapsed', value: formatTime(currentStatus?.elapsed_time), icon: '⏱️' },
            { label: 'Remaining', value: formatTime(currentStatus?.estimated_remaining), icon: '⏳' }
          ].map((stat, i) => (
            <motion.div 
              key={stat.label}
              className="p-4 bg-gradient-to-br from-gray-50 to-gray-100 dark:from-dark-900 dark:to-dark-800 rounded-xl text-center"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.1 }}
              whileHover={{ scale: 1.05, y: -5 }}
            >
              <div className="text-2xl mb-1">{stat.icon}</div>
              <motion.div 
                className="text-2xl font-bold text-gray-800 dark:text-gray-200"
                key={stat.value}
                initial={{ scale: 1.1 }}
                animate={{ scale: 1 }}
              >
                {stat.value}
              </motion.div>
              <div className="text-sm text-gray-600 dark:text-gray-400">{stat.label}</div>
            </motion.div>
          ))}
        </div>

        <motion.div 
          className="text-center p-4 bg-gray-50 dark:bg-dark-900 rounded-lg"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.3 }}
        >
          <span className="text-sm text-gray-600 dark:text-gray-400">Job ID: </span>
          <code className="font-mono text-primary-600 bg-primary-50 dark:bg-primary-900/30 px-2 py-1 rounded">
            {jobId}
          </code>
        </motion.div>

        {currentStatus?.status === 'running' && (
          <motion.div 
            className="flex justify-center"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
          >
            <div className="flex items-center gap-2 text-sm text-gray-600 dark:text-gray-400">
              <motion.span
                animate={{ opacity: [0.5, 1, 0.5] }}
                transition={{ duration: 1.5, repeat: Infinity }}
              >
                🐝
              </motion.span>
              <span>Bees are optimizing...</span>
              <motion.span
                animate={{ opacity: [0.5, 1, 0.5] }}
                transition={{ duration: 1.5, repeat: Infinity, delay: 0.5 }}
              >
                🐝
              </motion.span>
            </div>
          </motion.div>
        )}
      </div>
    </motion.div>
  )
}

export default JobStatus
