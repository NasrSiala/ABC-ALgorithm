import React from 'react'
import { Link, useLocation } from 'react-router-dom'
import { motion } from 'framer-motion'
import { useTheme } from '../App'
import clsx from 'clsx'

function Navbar() {
  const { darkMode, setDarkMode } = useTheme()
  const location = useLocation()

  const links = [
    { path: '/', label: 'Home', icon: '🏠' },
    { path: '/run', label: 'Run Experiment', icon: '🧪' },
    { path: '/history', label: 'History', icon: '📜' },
    { path: '/theory', label: 'Theory', icon: '📚' }
  ]

  return (
    <motion.nav 
      className="bg-white/80 dark:bg-dark-800/80 backdrop-blur-md shadow-md sticky top-0 z-50"
      initial={{ y: -100 }}
      animate={{ y: 0 }}
      transition={{ type: "spring", stiffness: 100 }}
    >
      <div className="container mx-auto px-4">
        <div className="flex items-center justify-between h-16">
          <motion.div
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
          >
            <Link to="/" className="text-xl font-bold flex items-center gap-2">
              <motion.span
                animate={{ rotate: [0, 10, -10, 0] }}
                transition={{ repeat: Infinity, duration: 2, repeatDelay: 3 }}
              >
                🐝
              </motion.span>
              <span className="bg-gradient-to-r from-yellow-500 to-orange-500 bg-clip-text text-transparent">
                ABC Platform
              </span>
            </Link>
          </motion.div>

          <div className="flex items-center space-x-1">
            {links.map((link, i) => (
              <motion.div
                key={link.path}
                initial={{ opacity: 0, y: -20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: i * 0.1 }}
              >
                <Link
                  to={link.path}
                  className={clsx(
                    'px-4 py-2 rounded-lg text-sm font-medium transition-all duration-200 flex items-center gap-2',
                    location.pathname === link.path
                      ? 'bg-primary-100 text-primary-700 dark:bg-primary-900/50 dark:text-primary-300 shadow-sm'
                      : 'text-gray-600 hover:text-gray-900 hover:bg-gray-100 dark:text-gray-300 dark:hover:text-white dark:hover:bg-dark-900'
                  )}
                >
                  <motion.span
                    whileHover={{ scale: 1.2, rotate: 10 }}
                    transition={{ type: "spring", stiffness: 400 }}
                  >
                    {link.icon}
                  </motion.span>
                  <span className="hidden md:inline">{link.label}</span>
                </Link>
              </motion.div>
            ))}

            <motion.button
              onClick={() => setDarkMode(!darkMode)}
              className="p-2 ml-2 rounded-lg bg-gray-100 dark:bg-dark-900 hover:bg-gray-200 dark:hover:bg-gray-700 transition-colors"
              whileHover={{ scale: 1.1, rotate: 15 }}
              whileTap={{ scale: 0.9 }}
            >
              <motion.span
                key={darkMode ? 'sun' : 'moon'}
                initial={{ rotate: -90, opacity: 0 }}
                animate={{ rotate: 0, opacity: 1 }}
                exit={{ rotate: 90, opacity: 0 }}
                transition={{ duration: 0.2 }}
              >
                {darkMode ? '☀️' : '🌙'}
              </motion.span>
            </motion.button>
          </div>
        </div>
      </div>
    </motion.nav>
  )
}

export default Navbar
