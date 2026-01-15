import React, { useState, useMemo } from 'react'

function ResultsTable({ data }) {
  const [sortKey, setSortKey] = useState('function_name')
  const [sortDir, setSortDir] = useState('asc')
  const [filter, setFilter] = useState('')

  const sortedData = useMemo(() => {
    let filtered = data
    if (filter) {
      const lowerFilter = filter.toLowerCase()
      filtered = data.filter(row =>
        row.function_name.toLowerCase().includes(lowerFilter) ||
        row.language.toLowerCase().includes(lowerFilter)
      )
    }

    return [...filtered].sort((a, b) => {
      const aVal = a[sortKey]
      const bVal = b[sortKey]
      const cmp = typeof aVal === 'string' ? aVal.localeCompare(bVal) : aVal - bVal
      return sortDir === 'asc' ? cmp : -cmp
    })
  }, [data, sortKey, sortDir, filter])

  const handleSort = (key) => {
    if (sortKey === key) {
      setSortDir(sortDir === 'asc' ? 'desc' : 'asc')
    } else {
      setSortKey(key)
      setSortDir('asc')
    }
  }

  const exportCSV = () => {
    const headers = ['function_name', 'dimension', 'variant', 'language', 'num_runs', 'best_fitness_mean', 'best_fitness_std', 'time_mean_ms']
    const csv = [
      headers.join(','),
      ...sortedData.map(row => headers.map(h => row[h]).join(','))
    ].join('\n')
    
    const blob = new Blob([csv], { type: 'text/csv' })
    const url = window.URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = 'results.csv'
    a.click()
  }

  const SortHeader = ({ label, field }) => (
    <th
      className="px-4 py-3 text-left cursor-pointer hover:bg-accent-500/10 dark:hover:bg-dark-900"
      onClick={() => handleSort(field)}
    >
      {label}
      {sortKey === field && (
        <span className="ml-1">{sortDir === 'asc' ? '↑' : '↓'}</span>
      )}
    </th>
  )

  return (
    <div className="space-y-4">
      <div className="flex justify-between items-center">
        <input
          type="text"
          placeholder="Filter by function or language..."
          className="input max-w-xs"
          value={filter}
          onChange={e => setFilter(e.target.value)}
          aria-label="Filter results by function or language"
        />
        <button onClick={exportCSV} className="btn btn-secondary">
          Export CSV
        </button>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full">
          <thead className="bg-tableHeader text-white">
            <tr>
              <SortHeader label="Function" field="function_name" />
              <SortHeader label="Dim" field="dimension" />
              <SortHeader label="Variant" field="variant" />
              <SortHeader label="Language" field="language" />
              <SortHeader label="Runs" field="num_runs" />
              <SortHeader label="Mean Fitness" field="best_fitness_mean" />
              <SortHeader label="Std" field="best_fitness_std" />
              <SortHeader label="Min" field="best_fitness_min" />
              <SortHeader label="Max" field="best_fitness_max" />
              <SortHeader label="Time (ms)" field="time_mean_ms" />
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-200 dark:divide-gray-700">
            {sortedData.map((row, idx) => (
              <tr key={idx} className="hover:bg-gray-50 dark:hover:bg-dark-900">
                <td className="px-4 py-3 capitalize">{row.function_name}</td>
                <td className="px-4 py-3">{row.dimension}</td>
                <td className="px-4 py-3 capitalize">{row.variant}</td>
                <td className="px-4 py-3">
                  <span className={`px-2 py-1 rounded text-xs ${
                    row.language === 'python' ? 'bg-blue-100 text-blue-800' : 'bg-green-100 text-green-800'
                  }`}>
                    {row.language}
                  </span>
                </td>
                <td className="px-4 py-3">{row.num_runs}</td>
                <td className="px-4 py-3 font-mono text-sm">{row.best_fitness_mean.toExponential(4)}</td>
                <td className="px-4 py-3 font-mono text-sm">{row.best_fitness_std.toExponential(2)}</td>
                <td className="px-4 py-3 font-mono text-sm">{row.best_fitness_min.toExponential(4)}</td>
                <td className="px-4 py-3 font-mono text-sm">{row.best_fitness_max.toExponential(4)}</td>
                <td className="px-4 py-3 font-mono text-sm">{row.time_mean_ms.toFixed(2)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="text-sm text-gray-500">
        Showing {sortedData.length} of {data.length} results
      </div>
    </div>
  )
}

export default ResultsTable
