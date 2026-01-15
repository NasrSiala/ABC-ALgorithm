import React from 'react'
import { Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { motion } from 'framer-motion'
import { apiClient } from '../api/client'

const containerVariants = {
  hidden: { opacity: 0 },
  visible: {
    opacity: 1,
    transition: { staggerChildren: 0.1 }
  }
}

const itemVariants = {
  hidden: { opacity: 0, y: 20 },
  visible: { opacity: 1, y: 0 }
}

const cardVariants = {
  hidden: { opacity: 0, scale: 0.9 },
  visible: { opacity: 1, scale: 1 },
  hover: { scale: 1.03, transition: { duration: 0.2 } }
}

function Home() {
  const { data: history } = useQuery({
    queryKey: ['history'],
    queryFn: () => apiClient.get('/experiments/history?limit=5').then(r => r.data),
    retry: 1
  })

  return (
    <motion.div
      className="space-y-8"
      variants={containerVariants}
      initial="hidden"
      animate="visible"
    >
      <motion.div 
        className="text-center py-16"
        variants={itemVariants}
      >
        <motion.div
          initial={{ scale: 0.5, opacity: 0 }}
          animate={{ scale: 1, opacity: 1 }}
          transition={{ duration: 0.5, type: "spring" }}
          className="mb-6"
        >
          <span className="text-6xl">🐝</span>
        </motion.div>
        <motion.h1 
          className="text-5xl font-bold mb-4 bg-gradient-to-r from-yellow-500 via-orange-500 to-red-500 bg-clip-text text-transparent"
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2 }}
        >
          ABC Algorithm Platform
        </motion.h1>
        <motion.p 
          className="text-xl text-gray-600 dark:text-gray-400 mb-8 max-w-2xl mx-auto"
          variants={itemVariants}
        >
          Comprehensive study and comparison of Artificial Bee Colony algorithm 
          implementations in Python and C++
        </motion.p>
        <motion.div 
          className="flex justify-center gap-4"
          variants={itemVariants}
        >
          <motion.div whileHover={{ scale: 1.05 }} whileTap={{ scale: 0.95 }}>
            <Link to="/run" className="btn btn-primary text-lg px-8 py-3 inline-flex items-center gap-2 shadow-lg hover:shadow-xl transition-shadow">
              <span>🚀</span> Run Experiment
            </Link>
          </motion.div>
          <motion.div whileHover={{ scale: 1.05 }} whileTap={{ scale: 0.95 }}>
            <Link to="/theory" className="btn btn-secondary text-lg px-8 py-3 inline-flex items-center gap-2">
              <span>📚</span> Learn More
            </Link>
          </motion.div>
        </motion.div>
      </motion.div>

      <motion.div 
        className="grid md:grid-cols-3 gap-6"
        variants={containerVariants}
      >
        {[
          { icon: "🐍", title: "Python Implementation", desc: "NumPy-based vectorized implementation with adaptive trial limit mechanism" },
          { icon: "⚡", title: "C++ Implementation", desc: "High-performance OpenMP parallelized implementation with memory optimization" },
          { icon: "📊", title: "Statistical Analysis", desc: "Comprehensive comparison with t-tests, effect sizes, and convergence analysis" }
        ].map((card, i) => (
          <motion.div
            key={i}
            className="card hover:shadow-xl transition-shadow cursor-pointer"
            variants={cardVariants}
            whileHover="hover"
          >
            <motion.span 
              className="text-4xl block mb-3"
              animate={{ rotate: [0, -10, 10, 0] }}
              transition={{ duration: 0.5, delay: i * 0.2 }}
            >
              {card.icon}
            </motion.span>
            <h3 className="text-lg font-semibold mb-2">{card.title}</h3>
            <p className="text-gray-600 dark:text-gray-400">{card.desc}</p>
          </motion.div>
        ))}
      </motion.div>

      <motion.div 
        className="grid md:grid-cols-2 gap-6"
        variants={containerVariants}
      >
        <motion.div className="card" variants={itemVariants}>
          <h3 className="text-lg font-semibold mb-4 flex items-center gap-2">
            <span>🎯</span> Benchmark Functions
          </h3>
          <div className="grid grid-cols-2 gap-2">
            {['Rastrigin', 'Ackley', 'Schwefel', 'Rosenbrock', 'Sphere', 'Griewank'].map((fn, i) => (
              <motion.div
                key={fn}
                className="px-3 py-2 bg-gray-100 dark:bg-dark-900 rounded-lg text-sm"
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: 0.5 + i * 0.1 }}
              >
                {fn}
              </motion.div>
            ))}
          </div>
        </motion.div>
        
        <motion.div className="card" variants={itemVariants}>
          <h3 className="text-lg font-semibold mb-4 flex items-center gap-2">
            <span>⚙️</span> Key Features
          </h3>
          <ul className="space-y-2">
            {[
              'Adaptive trial limit mechanism',
              'Real-time progress tracking',
              'Statistical comparison (Python vs C++)',
              'Publication-ready visualizations'
            ].map((feature, i) => (
              <motion.li
                key={i}
                className="flex items-center gap-2"
                initial={{ opacity: 0, x: 20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: 0.5 + i * 0.1 }}
              >
                <span className="text-green-500">✓</span> {feature}
              </motion.li>
            ))}
          </ul>
        </motion.div>
      </motion.div>

      {history && history.length > 0 && (
        <motion.div 
          className="card"
          variants={itemVariants}
        >
          <h2 className="text-xl font-semibold mb-4 flex items-center gap-2">
            <span>📜</span> Recent Experiments
          </h2>
          <div className="space-y-2">
            {history.map((job, i) => (
              <motion.div
                key={job.id}
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: i * 0.1 }}
              >
                <Link
                  to={`/results/${job.id}`}
                  className="block p-3 rounded-lg hover:bg-gray-100 dark:hover:bg-dark-900 transition-colors"
                >
                  <div className="flex justify-between items-center">
                    <span className="font-mono text-sm">{job.id.slice(0, 8)}...</span>
                    <span className={`px-2 py-1 rounded text-sm ${
                      job.status === 'completed' ? 'bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-200' :
                      job.status === 'running' ? 'bg-blue-100 text-blue-800 dark:bg-blue-900 dark:text-blue-200' :
                      job.status === 'failed' ? 'bg-red-100 text-red-800 dark:bg-red-900 dark:text-red-200' :
                      'bg-gray-100 text-gray-800 dark:bg-gray-800 dark:text-gray-200'
                    }`}>
                      {job.status}
                    </span>
                  </div>
                </Link>
              </motion.div>
            ))}
          </div>
          <motion.div whileHover={{ x: 5 }} className="mt-4">
            <Link to="/history" className="text-primary-600 hover:underline inline-flex items-center gap-1">
              View all experiments <span>→</span>
            </Link>
          </motion.div>
        </motion.div>
      )}
    </motion.div>
  )
}

export default Home
