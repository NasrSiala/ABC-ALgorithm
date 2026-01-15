import React, { useState, useMemo, useEffect } from 'react'
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts'

const COLORS = ['#3b82f6', '#ef4444', '#10b981', '#f59e0b', '#8b5cf6', '#ec4899']

function ConvergencePlot({ data }) {
  const [logScale, setLogScale] = useState(true)
  const [selectedConfigs, setSelectedConfigs] = useState(new Set())

  // Update selected configs when data changes
  useEffect(() => {
    if (data && data.length > 0) {
      setSelectedConfigs(new Set(data.map((_, i) => i)))
    }
  }, [data])

  const chartData = useMemo(() => {
    if (!data || data.length === 0) return []

    const maxLen = Math.max(...data.map(d => d.iterations?.length || 0))
    const result = []

    for (let i = 0; i < maxLen; i++) {
      const point = { iteration: i }
      data.forEach((config, idx) => {
        if (selectedConfigs.has(idx) && config.mean_fitness && config.mean_fitness[i] !== undefined) {
          const key = `${config.function_name}_${config.dimension}_${config.language}`
          point[key] = config.mean_fitness[i]
        }
      })
      result.push(point)
    }

    return result
  }, [data, selectedConfigs])

  const toggleConfig = (idx) => {
    setSelectedConfigs(prev => {
      const next = new Set(prev)
      if (next.has(idx)) next.delete(idx)
      else next.add(idx)
      return next
    })
  }

  if (!data || data.length === 0) {
    return <div className="text-center py-8 text-gray-500">No convergence data available</div>
  }

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center gap-4">
        <label className="flex items-center gap-2" htmlFor="log-scale-toggle">
          <input
            id="log-scale-toggle"
            type="checkbox"
            checked={logScale}
            onChange={e => setLogScale(e.target.checked)}
          />
          Log Scale
        </label>
        <div className="flex flex-wrap gap-2">
          {data.map((config, idx) => (
            <button
              key={idx}
              onClick={() => toggleConfig(idx)}
              className={`px-2 py-1 text-xs rounded ${
                selectedConfigs.has(idx)
                  ? 'bg-primary-600 text-white'
                  : 'bg-gray-200 dark:bg-dark-900'
              }`}
            >
              {config.function_name} D{config.dimension} ({config.language})
            </button>
          ))}
        </div>
      </div>

      <ResponsiveContainer width="100%" height={400}>
        <LineChart data={chartData} margin={{ top: 5, right: 30, left: 20, bottom: 5 }}>
          <CartesianGrid strokeDasharray="3 3" opacity={0.3} />
          <XAxis
            dataKey="iteration"
            label={{ value: 'Iteration', position: 'insideBottom', offset: -5 }}
          />
          <YAxis
            scale={logScale ? 'log' : 'auto'}
            domain={logScale ? ['auto', 'auto'] : [0, 'auto']}
            label={{ value: 'Best Fitness', angle: -90, position: 'insideLeft' }}
            tickFormatter={val => val.toExponential(1)}
          />
          <Tooltip
            formatter={(value) => [value.toExponential(4), 'Fitness']}
            labelFormatter={(label) => `Iteration ${label}`}
          />
          <Legend />
          {data.map((config, idx) => {
            if (!selectedConfigs.has(idx)) return null
            const key = `${config.function_name}_${config.dimension}_${config.language}`
            return (
              <Line
                key={key}
                type="monotone"
                dataKey={key}
                stroke={COLORS[idx % COLORS.length]}
                dot={false}
                strokeWidth={2}
                name={`${config.function_name} D${config.dimension} (${config.language})`}
              />
            )
          })}
        </LineChart>
      </ResponsiveContainer>
    </div>
  )
}

export default ConvergencePlot
