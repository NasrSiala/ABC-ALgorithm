import React from 'react'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, Cell } from 'recharts'
import { motion } from 'framer-motion'

function ComparisonChart({ data }) {
  if (!data || data.length === 0) {
    return (
      <motion.div 
        className="text-center py-8"
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
      >
        <span className="text-4xl mb-4 block">🐍</span>
        <p className="text-gray-500 dark:text-gray-400">
          Python-only experiment - no comparison data available
        </p>
        <p className="text-sm text-gray-400 mt-2">
          Run with "Both" languages to see Python vs C++ comparison
        </p>
      </motion.div>
    )
  }

  const chartData = data.map(item => ({
    name: `${item.function_name} D${item.dimension}`,
    python: item.python_mean,
    cpp: item.cpp_mean,
    speedup: item.speedup || 1,
    pValue: item.p_value,
    significant: item.significant
  }))

  return (
    <div className="space-y-6">
      <div className="grid md:grid-cols-2 gap-6">
        <div>
          <h3 className="text-lg font-semibold mb-4">Fitness Comparison</h3>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={chartData} margin={{ top: 20, right: 30, left: 20, bottom: 60 }}>
              <CartesianGrid strokeDasharray="3 3" opacity={0.3} />
              <XAxis 
                dataKey="name" 
                angle={-45} 
                textAnchor="end" 
                height={80}
                interval={0}
                tick={{ fontSize: 12 }}
              />
              <YAxis 
                tickFormatter={val => val.toExponential(1)}
                label={{ value: 'Mean Fitness', angle: -90, position: 'insideLeft' }}
              />
              <Tooltip 
                formatter={(value, name) => [value.toExponential(4), name === 'python' ? 'Python' : 'C++']}
              />
              <Legend />
              <Bar dataKey="python" fill="#3b82f6" name="Python" />
              <Bar dataKey="cpp" fill="#10b981" name="C++" />
            </BarChart>
          </ResponsiveContainer>
        </div>

        <div>
          <h3 className="text-lg font-semibold mb-4">Execution Time Speedup</h3>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={chartData} margin={{ top: 20, right: 30, left: 20, bottom: 60 }}>
              <CartesianGrid strokeDasharray="3 3" opacity={0.3} />
              <XAxis 
                dataKey="name" 
                angle={-45} 
                textAnchor="end" 
                height={80}
                interval={0}
                tick={{ fontSize: 12 }}
              />
              <YAxis 
                label={{ value: 'Speedup (×)', angle: -90, position: 'insideLeft' }}
              />
              <Tooltip 
                formatter={(value) => [`${value.toFixed(2)}×`, 'C++ Speedup']}
              />
              <Bar dataKey="speedup" name="C++ Speedup">
                {chartData.map((entry, index) => (
                  <Cell 
                    key={`cell-${index}`} 
                    fill={entry.speedup > 1 ? '#10b981' : '#ef4444'} 
                  />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full text-sm">
          <thead className="bg-gray-100 dark:bg-dark-900">
            <tr>
              <th className="px-4 py-2 text-left">Configuration</th>
              <th className="px-4 py-2 text-left">Python Mean</th>
              <th className="px-4 py-2 text-left">C++ Mean</th>
              <th className="px-4 py-2 text-left">p-value</th>
              <th className="px-4 py-2 text-left">Significant</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-200 dark:divide-gray-700">
            {chartData.map((row, idx) => (
              <tr key={idx} className="hover:bg-gray-50 dark:hover:bg-dark-900">
                <td className="px-4 py-2 font-medium">{row.name}</td>
                <td className="px-4 py-2 font-mono">{row.python?.toExponential(4) || 'N/A'}</td>
                <td className="px-4 py-2 font-mono">{row.cpp?.toExponential(4) || 'N/A'}</td>
                <td className="px-4 py-2 font-mono">{row.pValue?.toFixed(4) || 'N/A'}</td>
                <td className="px-4 py-2">
                  <span className={`px-2 py-1 rounded text-xs ${
                    row.significant 
                      ? 'bg-green-100 text-green-800 dark:bg-green-900/50 dark:text-green-200' 
                      : 'bg-gray-100 text-gray-800 dark:bg-gray-800 dark:text-gray-200'
                  }`}>
                    {row.significant ? 'Yes' : 'No'}
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}

export default ComparisonChart
