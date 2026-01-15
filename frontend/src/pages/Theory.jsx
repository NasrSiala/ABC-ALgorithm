import React from 'react'
import { motion } from 'framer-motion'

const containerVariants = {
  hidden: { opacity: 0 },
  visible: { opacity: 1, transition: { staggerChildren: 0.1 } }
}

const itemVariants = {
  hidden: { opacity: 0, y: 20 },
  visible: { opacity: 1, y: 0 }
}

function Theory() {
  return (
    <motion.div 
      className="max-w-4xl mx-auto"
      variants={containerVariants}
      initial="hidden"
      animate="visible"
    >
      <motion.div 
        className="text-center mb-12"
        variants={itemVariants}
      >
        <motion.span 
          className="text-6xl block mb-4"
          animate={{ y: [0, -10, 0] }}
          transition={{ duration: 2, repeat: Infinity }}
        >
          🐝
        </motion.span>
        <h1 className="text-4xl font-bold mb-4 bg-gradient-to-r from-yellow-500 to-orange-500 bg-clip-text text-transparent">
          Artificial Bee Colony Algorithm
        </h1>
        <p className="text-gray-600 dark:text-gray-400">
          A swarm-based metaheuristic optimization algorithm inspired by honey bee foraging
        </p>
      </motion.div>

      <div className="space-y-8">
        <motion.section className="card" variants={itemVariants}>
          <h2 className="text-2xl font-bold mb-4 flex items-center gap-2">
            <span>📖</span> Overview
          </h2>
          <p className="text-gray-700 dark:text-gray-300 leading-relaxed">
            The Artificial Bee Colony (ABC) algorithm was proposed by Karaboga in 2005. 
            It mimics the intelligent foraging behavior of honey bee swarms to solve 
            numerical optimization problems. The algorithm has been successfully applied 
            to various domains including engineering design, neural network training, 
            and feature selection.
          </p>
        </motion.section>

        <motion.section className="card" variants={itemVariants}>
          <h2 className="text-2xl font-bold mb-4 flex items-center gap-2">
            <span>🐝</span> Algorithm Phases
          </h2>
          
          <div className="space-y-6">
            {[
              {
                title: "1. Employed Bee Phase",
                icon: "👷",
                desc: "Each employed bee is associated with a food source (solution). They search for new sources in the neighborhood using:",
                formula: "v_ij = x_ij + φ_ij(x_ij - x_kj)"
              },
              {
                title: "2. Onlooker Bee Phase", 
                icon: "👀",
                desc: "Onlooker bees select food sources based on probability proportional to their quality:",
                formula: "P_i = fit_i / Σ(fit_k)"
              },
              {
                title: "3. Scout Bee Phase",
                icon: "🔍", 
                desc: "If a source cannot be improved within trial limit iterations, the bee becomes a scout and discovers a new random source.",
                formula: "x_ij = L_j + rand(0,1) × (U_j - L_j)"
              }
            ].map((phase, i) => (
              <motion.div 
                key={i}
                className="p-4 bg-gradient-to-r from-gray-50 to-gray-100 dark:from-dark-900 dark:to-dark-800 rounded-xl"
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: 0.2 + i * 0.1 }}
              >
                <h3 className="text-lg font-semibold mb-2 flex items-center gap-2">
                  <span>{phase.icon}</span> {phase.title}
                </h3>
                <p className="text-gray-600 dark:text-gray-400 mb-3">{phase.desc}</p>
                <code className="block bg-dark-900 dark:bg-black text-green-400 p-3 rounded-lg font-mono text-sm">
                  {phase.formula}
                </code>
              </motion.div>
            ))}
          </div>
        </motion.section>

        <motion.section className="card" variants={itemVariants}>
          <h2 className="text-2xl font-bold mb-4 flex items-center gap-2">
            <span>⚡</span> Adaptive Trial Limit Mechanism
          </h2>
          <p className="text-gray-700 dark:text-gray-300 mb-4">
            This implementation includes an adaptive trial limit that dynamically adjusts 
            based on optimization progress:
          </p>
          <ul className="space-y-2">
            {[
              "Detects stagnation when improvement rate falls below threshold",
              "Decreases trial limit to encourage more exploration",
              "Increases trial limit when good progress is made",
              "Balances exploration vs exploitation automatically"
            ].map((item, i) => (
              <motion.li 
                key={i}
                className="flex items-center gap-2"
                initial={{ opacity: 0, x: -10 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: 0.3 + i * 0.1 }}
              >
                <span className="text-green-500">✓</span> {item}
              </motion.li>
            ))}
          </ul>
        </motion.section>

        <motion.section className="card" variants={itemVariants}>
          <h2 className="text-2xl font-bold mb-4 flex items-center gap-2">
            <span>🎯</span> Benchmark Functions
          </h2>
          
          <div className="grid md:grid-cols-2 gap-4">
            {[
              { name: "Rastrigin", formula: "f(x) = 10n + Σ(x²ᵢ - 10cos(2πxᵢ))", bounds: "[-5.12, 5.12]", type: "Multimodal" },
              { name: "Ackley", formula: "f(x) = -20exp(-0.2√(Σx²ᵢ/n)) - exp(Σcos(2πxᵢ)/n) + 20 + e", bounds: "[-32.768, 32.768]", type: "Multimodal" },
              { name: "Rosenbrock", formula: "f(x) = Σ[100(xᵢ₊₁ - x²ᵢ)² + (1 - xᵢ)²]", bounds: "[-5, 10]", type: "Unimodal" },
              { name: "Schwefel", formula: "f(x) = 418.9829n - Σxᵢsin(√|xᵢ|)", bounds: "[-500, 500]", type: "Multimodal" }
            ].map((func, i) => (
              <motion.div 
                key={func.name}
                className="p-4 border border-gray-200 dark:border-gray-700 rounded-xl"
                whileHover={{ scale: 1.02, borderColor: '#3b82f6' }}
                transition={{ duration: 0.2 }}
              >
                <h3 className="font-bold text-lg mb-2">{func.name}</h3>
                <p className="text-xs text-gray-500 mb-2">Bounds: {func.bounds} | {func.type}</p>
                <code className="text-xs bg-gray-100 dark:bg-dark-900 p-2 rounded block overflow-x-auto">
                  {func.formula}
                </code>
              </motion.div>
            ))}
          </div>
        </motion.section>

        <motion.section className="card" variants={itemVariants}>
          <h2 className="text-2xl font-bold mb-4 flex items-center gap-2">
            <span>⚙️</span> Parameters
          </h2>
          
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead className="bg-gray-100 dark:bg-dark-900">
                <tr>
                  <th className="px-4 py-2 text-left">Parameter</th>
                  <th className="px-4 py-2 text-left">Description</th>
                  <th className="px-4 py-2 text-left">Typical Range</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-200 dark:divide-gray-700">
                {[
                  ["Colony Size", "Number of food sources (solutions)", "20-100"],
                  ["Max Iterations", "Maximum optimization cycles", "500-5000"],
                  ["Trial Limit", "Abandonment threshold", "colony_size × dimension"]
                ].map(([param, desc, range], i) => (
                  <motion.tr 
                    key={param}
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    transition={{ delay: 0.3 + i * 0.1 }}
                  >
                    <td className="px-4 py-2 font-medium">{param}</td>
                    <td className="px-4 py-2 text-gray-600 dark:text-gray-400">{desc}</td>
                    <td className="px-4 py-2"><code className="bg-gray-100 dark:bg-dark-900 px-2 py-1 rounded">{range}</code></td>
                  </motion.tr>
                ))}
              </tbody>
            </table>
          </div>
        </motion.section>

        <motion.section className="card" variants={itemVariants}>
          <h2 className="text-2xl font-bold mb-4 flex items-center gap-2">
            <span>📚</span> References
          </h2>
          <ul className="space-y-2 text-gray-700 dark:text-gray-300">
            <li>• Karaboga, D. (2005). An idea based on honey bee swarm for numerical optimization.</li>
            <li>• Karaboga, D., & Basturk, B. (2007). A powerful and efficient algorithm for numerical function optimization: ABC algorithm.</li>
            <li>• Karaboga, D., & Akay, B. (2009). A comparative study of ABC algorithm.</li>
          </ul>
        </motion.section>
      </div>
    </motion.div>
  )
}

export default Theory
