import React, { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useQuery, useMutation } from '@tanstack/react-query'
import { motion, AnimatePresence } from 'framer-motion'
import toast from 'react-hot-toast'
import { apiClient } from '../api/client'
import ExperimentForm from '../components/ExperimentForm'
import JobStatus from '../components/JobStatus'

const pageVariants = {
  initial: { opacity: 0, x: -20 },
  animate: { opacity: 1, x: 0 },
  exit: { opacity: 0, x: 20 }
}

function RunExperiment() {
  const navigate = useNavigate()
  const [activeJob, setActiveJob] = useState(null)

  const { data: presets, isLoading: presetsLoading } = useQuery({
    queryKey: ['presets'],
    queryFn: () => apiClient.get('/experiments/presets').then(r => r.data),
    retry: 2
  })

  const runMutation = useMutation({
    mutationFn: (config) => apiClient.post('/experiments/run', config).then(r => r.data),
    onSuccess: (data) => {
      toast.success('Experiment started successfully!', { icon: '🚀' })
      setActiveJob(data.id)
    },
    onError: (err) => {
      toast.error(err.response?.data?.detail || 'Failed to start experiment', { icon: '❌' })
    }
  })

  const handleSubmit = (config) => {
    runMutation.mutate(config)
  }

  const handleJobComplete = (jobId) => {
    toast.success('Experiment completed!', { icon: '✅' })
    navigate(`/results/${jobId}`)
  }

  return (
    <motion.div
      className="max-w-4xl mx-auto space-y-8"
      variants={pageVariants}
      initial="initial"
      animate="animate"
      exit="exit"
    >
      <motion.div
        initial={{ opacity: 0, y: -20 }}
        animate={{ opacity: 1, y: 0 }}
      >
        <h1 className="text-3xl font-bold mb-2 flex items-center gap-3">
          <motion.span
            animate={{ rotate: [0, 360] }}
            transition={{ duration: 2, repeat: Infinity, ease: "linear" }}
          >
            🧪
          </motion.span>
          Run Experiment
        </h1>
        <p className="text-gray-600 dark:text-gray-400">
          Configure and run ABC algorithm experiments with real-time progress tracking
        </p>
      </motion.div>

      <AnimatePresence mode="wait">
        {activeJob ? (
          <motion.div
            key="job-status"
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
            exit={{ opacity: 0, scale: 0.95 }}
          >
            <JobStatus jobId={activeJob} onComplete={handleJobComplete} />
          </motion.div>
        ) : (
          <motion.div
            key="experiment-form"
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
            exit={{ opacity: 0, scale: 0.95 }}
          >
            {presetsLoading ? (
              <div className="card text-center py-12">
                <motion.div
                  animate={{ rotate: 360 }}
                  transition={{ duration: 1, repeat: Infinity, ease: "linear" }}
                  className="text-4xl inline-block"
                >
                  ⏳
                </motion.div>
                <p className="mt-4 text-gray-600 dark:text-gray-400">Loading presets...</p>
              </div>
            ) : (
              <ExperimentForm
                presets={presets}
                onSubmit={handleSubmit}
                isLoading={runMutation.isPending}
              />
            )}
          </motion.div>
        )}
      </AnimatePresence>
    </motion.div>
  )
}

export default RunExperiment
