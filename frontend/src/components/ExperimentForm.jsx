import React, { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import clsx from 'clsx'

const FUNCTIONS = ['rastrigin', 'ackley', 'schwefel', 'rosenbrock', 'sphere', 'griewank']
const DIMENSIONS = [10, 20, 30, 50]

const containerVariants = {
  hidden: { opacity: 0 },
  visible: { opacity: 1, transition: { staggerChildren: 0.1 } }
}

const itemVariants = {
  hidden: { opacity: 0, y: 20 },
  visible: { opacity: 1, y: 0 }
}

function ExperimentForm({ presets, onSubmit, isLoading }) {
  const [config, setConfig] = useState({
    functions: ['rastrigin'],
    dimensions: [10],
    runs_per_config: 30,
    colony_size: 50,
    max_iterations: 1000,
    trial_limit: 100,
    variant: 'standard',
    language: 'both',
    base_seed: 42,
    save_convergence: true
  })
  const [showAdvanced, setShowAdvanced] = useState(false)

  const handleFunctionToggle = (func) => {
    setConfig(prev => ({
      ...prev,
      functions: prev.functions.includes(func)
        ? prev.functions.filter(f => f !== func)
        : [...prev.functions, func]
    }))
  }

  const handleDimensionToggle = (dim) => {
    setConfig(prev => ({
      ...prev,
      dimensions: prev.dimensions.includes(dim)
        ? prev.dimensions.filter(d => d !== dim)
        : [...prev.dimensions, dim]
    }))
  }

  const applyPreset = (presetName) => {
    if (presets && presets[presetName]) {
      setConfig({ ...config, ...presets[presetName].config })
    }
  }

  const handleSubmit = (e) => {
    e.preventDefault()
    if (config.functions.length === 0) {
      alert('Please select at least one function')
      return
    }
    if (config.dimensions.length === 0) {
      alert('Please select at least one dimension')
      return
    }
    onSubmit(config)
  }

  const totalRuns = config.functions.length * config.dimensions.length * config.runs_per_config * (config.language === 'both' ? 2 : 1)

  return (
    <motion.form 
      onSubmit={handleSubmit} 
      className="space-y-6"
      variants={containerVariants}
      initial="hidden"
      animate="visible"
    >
      {presets && (
        <motion.div className="card" variants={itemVariants}>
          <h3 className="text-lg font-semibold mb-3 flex items-center gap-2">
            <span>⚡</span> Quick Presets
          </h3>
          <div className="flex flex-wrap gap-2">
            {Object.entries(presets).map(([name, preset], i) => (
              <motion.button
                key={name}
                type="button"
                onClick={() => applyPreset(name)}
                className="btn btn-secondary text-sm"
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
                initial={{ opacity: 0, scale: 0.8 }}
                animate={{ opacity: 1, scale: 1 }}
                transition={{ delay: i * 0.1 }}
              >
                {preset.name}
              </motion.button>
            ))}
          </div>
        </motion.div>
      )}

      <motion.div className="card" variants={itemVariants}>
        <h3 className="text-lg font-semibold mb-4 flex items-center gap-2">
          <span>🎯</span> Benchmark Functions
        </h3>
        <div className="grid grid-cols-3 md:grid-cols-6 gap-2">
          {FUNCTIONS.map((func, i) => (
            <motion.button
              key={func}
              type="button"
              onClick={() => handleFunctionToggle(func)}
              className={clsx(
                'px-3 py-3 rounded-lg text-sm font-medium transition-all capitalize',
                config.functions.includes(func)
                  ? 'bg-gradient-to-r from-primary-500 to-primary-600 text-white shadow-lg'
                  : 'bg-gray-100 dark:bg-dark-900 hover:bg-gray-200 dark:hover:bg-gray-700'
              )}
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.05 }}
            >
              {func}
            </motion.button>
          ))}
        </div>
      </motion.div>

      <motion.div className="card" variants={itemVariants}>
        <h3 className="text-lg font-semibold mb-4 flex items-center gap-2">
          <span>📐</span> Dimensions
        </h3>
        <div className="flex flex-wrap gap-2">
          {DIMENSIONS.map((dim, i) => (
            <motion.button
              key={dim}
              type="button"
              onClick={() => handleDimensionToggle(dim)}
              className={clsx(
                'px-6 py-3 rounded-lg font-medium transition-all',
                config.dimensions.includes(dim)
                  ? 'bg-gradient-to-r from-green-500 to-emerald-600 text-white shadow-lg'
                  : 'bg-gray-100 dark:bg-dark-900 hover:bg-gray-200 dark:hover:bg-gray-700'
              )}
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: i * 0.1 }}
            >
              D = {dim}
            </motion.button>
          ))}
        </div>
      </motion.div>

      <motion.div className="card" variants={itemVariants}>
        <h3 className="text-lg font-semibold mb-4 flex items-center gap-2">
          <span>⚙️</span> Configuration
        </h3>
        <div className="grid md:grid-cols-2 gap-4">
          <div>
            <label className="label">Runs per Configuration</label>
            <input
              type="number"
              className="input"
              value={config.runs_per_config}
              onChange={e => setConfig({ ...config, runs_per_config: parseInt(e.target.value) || 1 })}
              min={1}
              max={100}
            />
          </div>
          <div>
            <label className="label">Implementation Language</label>
            <select
              className="input"
              value={config.language}
              onChange={e => setConfig({ ...config, language: e.target.value })}
            >
              <option value="both">🐍 + ⚡ Both (Python + C++)</option>
              <option value="python">🐍 Python Only</option>
              <option value="cpp">⚡ C++ Only</option>
            </select>
          </div>
          <div>
            <label className="label">Algorithm Variant</label>
            <select
              className="input"
              value={config.variant}
              onChange={e => setConfig({ ...config, variant: e.target.value })}
            >
              <option value="standard">Standard ABC</option>
              <option value="adaptive">Adaptive Trial Limit</option>
            </select>
          </div>
          <div>
            <label className="label">Base Random Seed</label>
            <input
              type="number"
              className="input"
              value={config.base_seed}
              onChange={e => setConfig({ ...config, base_seed: parseInt(e.target.value) || 42 })}
            />
          </div>
        </div>
      </motion.div>

      <motion.button
        type="button"
        onClick={() => setShowAdvanced(!showAdvanced)}
        className="text-primary-600 hover:underline flex items-center gap-2"
        whileHover={{ x: 5 }}
      >
        <motion.span
          animate={{ rotate: showAdvanced ? 90 : 0 }}
          transition={{ duration: 0.2 }}
        >
          ▶
        </motion.span>
        {showAdvanced ? 'Hide' : 'Show'} Advanced Options
      </motion.button>

      <AnimatePresence>
        {showAdvanced && (
          <motion.div
            className="card"
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: 'auto' }}
            exit={{ opacity: 0, height: 0 }}
            transition={{ duration: 0.3 }}
          >
            <h3 className="text-lg font-semibold mb-4 flex items-center gap-2">
              <span>🔧</span> Algorithm Parameters
            </h3>
            <div className="grid md:grid-cols-3 gap-4">
              <div>
                <label className="label">Colony Size</label>
                <input
                  type="number"
                  className="input"
                  value={config.colony_size}
                  onChange={e => setConfig({ ...config, colony_size: parseInt(e.target.value) || 50 })}
                  min={10}
                  max={500}
                />
              </div>
              <div>
                <label className="label">Max Iterations</label>
                <input
                  type="number"
                  className="input"
                  value={config.max_iterations}
                  onChange={e => setConfig({ ...config, max_iterations: parseInt(e.target.value) || 1000 })}
                  min={100}
                  max={10000}
                />
              </div>
              <div>
                <label className="label">Trial Limit</label>
                <input
                  type="number"
                  className="input"
                  value={config.trial_limit}
                  onChange={e => setConfig({ ...config, trial_limit: parseInt(e.target.value) || 100 })}
                  min={10}
                  max={1000}
                />
              </div>
            </div>
            <motion.div 
              className="mt-4"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              transition={{ delay: 0.2 }}
            >
              <label className="flex items-center gap-2 cursor-pointer">
                <input
                  type="checkbox"
                  checked={config.save_convergence}
                  onChange={e => setConfig({ ...config, save_convergence: e.target.checked })}
                  className="w-5 h-5 rounded text-primary-600"
                />
                <span>Save convergence history for visualization</span>
              </label>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>

      <motion.div 
        className="card bg-gradient-to-r from-gray-50 to-gray-100 dark:from-dark-800 dark:to-dark-900"
        variants={itemVariants}
      >
        <div className="flex justify-between items-center">
          <div>
            <p className="text-sm text-gray-600 dark:text-gray-400">Total experiment runs:</p>
            <motion.p 
              className="text-3xl font-bold text-primary-600"
              key={totalRuns}
              initial={{ scale: 1.2 }}
              animate={{ scale: 1 }}
            >
              {totalRuns}
            </motion.p>
          </div>
          <motion.button
            type="submit"
            disabled={isLoading || config.functions.length === 0 || config.dimensions.length === 0}
            className="btn btn-primary px-8 py-4 text-lg disabled:opacity-50 flex items-center gap-2 shadow-xl"
            whileHover={{ scale: 1.05, boxShadow: "0 20px 40px rgba(59, 130, 246, 0.3)" }}
            whileTap={{ scale: 0.95 }}
          >
            {isLoading ? (
              <>
                <motion.span
                  animate={{ rotate: 360 }}
                  transition={{ duration: 1, repeat: Infinity, ease: "linear" }}
                >
                  ⏳
                </motion.span>
                Starting...
              </>
            ) : (
              <>
                <span>🚀</span>
                Run Experiment
              </>
            )}
          </motion.button>
        </div>
      </motion.div>
    </motion.form>
  )
}

export default ExperimentForm
