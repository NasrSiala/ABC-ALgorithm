import React from 'react'
import { Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { motion } from 'framer-motion'
import { apiClient } from '../api/client'

const containerVariants = {
  hidden: { opacity: 0 },
  visible: { opacity: 1, transition: { staggerChildren: 0.05 } }
}

const rowVariants = {
  hidden: { opacity: 0, x: -20 },
  visible: { opacity: 1, x: 0 }
}

function History() {
  const { data: history, isLoading, error } = useQuery({
    queryKey: ['history'],
    queryFn: () => apiClient.get('/experiments/history?limit=50').then(r => r.data),
    retry: 2
  })

  if (isLoading) {
    return (
      <motion.div 
        className="text-center py-12"
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
      >
        <motion.div
          animate={{ rotate: 360 }}
          transition={{ duration: 1, repeat: Infinity, ease: "linear" }}
          className="text-5xl inline-block"
        >
          🔄
        </motion.div>
        <p className="mt-4 text-gray-600 dark:text-gray-400">Loading history...</p>
      </motion.div>
    )
  }

  if (error) {
    return (
      <motion.div 
        className="card text-center py-12"
        initial={{ opacity: 0, scale: 0.9 }}
        animate={{ opacity: 1, scale: 1 }}
      >
        <span className="text-5xl">❌</span>
        <p className="mt-4 text-gray-600 dark:text-gray-400">Failed to load history</p>
      </motion.div>
    )
  }

  return (
    <motion.div 
      className="space-y-6"
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
    >
      <motion.h1 
        className="text-3xl font-bold flex items-center gap-3"
        initial={{ opacity: 0, y: -20 }}
        animate={{ opacity: 1, y: 0 }}
      >
        <span>📜</span> Experiment History
      </motion.h1>

      {history && history.length > 0 ? (
        <motion.div 
          className="card overflow-hidden"
          variants={containerVariants}
          initial="hidden"
          animate="visible"
        >
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead className="bg-gradient-to-r from-gray-100 to-gray-50 dark:from-dark-900 dark:to-dark-800">
                <tr>
                  <th className="px-4 py-3 text-left font-semibold">ID</th>
                  <th className="px-4 py-3 text-left font-semibold">Status</th>
                  <th className="px-4 py-3 text-left font-semibold">Progress</th>
                  <th className="px-4 py-3 text-left font-semibold">Created</th>
                  <th className="px-4 py-3 text-left font-semibold">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-200 dark:divide-gray-700">
                {history.map((job, i) => (
                  <motion.tr 
                    key={job.id} 
                    className="hover:bg-gray-50 dark:hover:bg-dark-900 transition-colors"
                    variants={rowVariants}
                    whileHover={{ backgroundColor: 'rgba(59, 130, 246, 0.05)' }}
                  >
                    <td className="px-4 py-3">
                      <code className="font-mono text-sm bg-gray-100 dark:bg-dark-900 px-2 py-1 rounded">
                        {job.id.slice(0, 8)}
                      </code>
                    </td>
                    <td className="px-4 py-3">
                      <motion.span 
                        className={`px-3 py-1 rounded-full text-sm font-medium inline-flex items-center gap-1 ${
                          job.status === 'completed' ? 'bg-green-100 text-green-800 dark:bg-green-900/50 dark:text-green-200' :
                          job.status === 'running' ? 'bg-blue-100 text-blue-800 dark:bg-blue-900/50 dark:text-blue-200' :
                          job.status === 'failed' ? 'bg-red-100 text-red-800 dark:bg-red-900/50 dark:text-red-200' :
                          'bg-gray-100 text-gray-800 dark:bg-gray-800 dark:text-gray-200'
                        }`}
                        whileHover={{ scale: 1.05 }}
                      >
                        <span>
                          {job.status === 'completed' ? '✅' :
                           job.status === 'running' ? '🔄' :
                           job.status === 'failed' ? '❌' : '⏳'}
                        </span>
                        {job.status}
                      </motion.span>
                    </td>
                    <td className="px-4 py-3">
                      <div className="flex items-center gap-2">
                        <div className="w-24 bg-gray-200 dark:bg-gray-700 rounded-full h-2 overflow-hidden">
                          <motion.div
                            className={`h-2 rounded-full ${
                              job.status === 'completed' ? 'bg-green-500' :
                              job.status === 'running' ? 'bg-blue-500' :
                              'bg-gray-400'
                            }`}
                            initial={{ width: 0 }}
                            animate={{ width: `${job.progress}%` }}
                            transition={{ duration: 0.5, delay: i * 0.05 }}
                          />
                        </div>
                        <span className="text-sm text-gray-600 dark:text-gray-400 w-12">
                          {job.progress}%
                        </span>
                      </div>
                    </td>
                    <td className="px-4 py-3 text-sm text-gray-600 dark:text-gray-400">
                      {new Date(job.created_at).toLocaleString()}
                    </td>
                    <td className="px-4 py-3">
                      <motion.div whileHover={{ scale: 1.05 }} whileTap={{ scale: 0.95 }}>
                        <Link
                          to={`/results/${job.id}`}
                          className="text-primary-600 hover:text-primary-700 font-medium inline-flex items-center gap-1"
                        >
                          View <span>→</span>
                        </Link>
                      </motion.div>
                    </td>
                  </motion.tr>
                ))}
              </tbody>
            </table>
          </div>
        </motion.div>
      ) : (
        <motion.div 
          className="card text-center py-16"
          initial={{ opacity: 0, scale: 0.9 }}
          animate={{ opacity: 1, scale: 1 }}
        >
          <motion.span 
            className="text-6xl block mb-4"
            animate={{ y: [0, -10, 0] }}
            transition={{ duration: 2, repeat: Infinity }}
          >
            🧪
          </motion.span>
          <p className="text-gray-600 dark:text-gray-400 mb-6">No experiments yet</p>
          <motion.div whileHover={{ scale: 1.05 }} whileTap={{ scale: 0.95 }}>
            <Link to="/run" className="btn btn-primary inline-flex items-center gap-2">
              <span>🚀</span> Run your first experiment
            </Link>
          </motion.div>
        </motion.div>
      )}
    </motion.div>
  )
}

export default History
