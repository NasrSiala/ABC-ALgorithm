import React, { useState, createContext, useContext } from 'react'
import { BrowserRouter, Routes, Route, useLocation } from 'react-router-dom'
import { Toaster } from 'react-hot-toast'
import { AnimatePresence } from 'framer-motion'
import Navbar from './components/Navbar'
import BeeSwarm from './components/BeeSwarm'
import Home from './pages/Home'
import RunExperiment from './pages/RunExperiment'
import Results from './pages/Results'
import Theory from './pages/Theory'
import History from './pages/History'

const ThemeContext = createContext()
export const useTheme = () => useContext(ThemeContext)

function AnimatedRoutes() {
  const location = useLocation()
  
  return (
    <AnimatePresence mode="wait">
      <Routes location={location} key={location.pathname}>
        <Route path="/" element={<Home />} />
        <Route path="/run" element={<RunExperiment />} />
        <Route path="/results/:jobId" element={<Results />} />
        <Route path="/history" element={<History />} />
        <Route path="/theory" element={<Theory />} />
      </Routes>
    </AnimatePresence>
  )
}

function App() {
  const [darkMode, setDarkMode] = useState(false)

  return (
    <ThemeContext.Provider value={{ darkMode, setDarkMode }}>
      <div className={darkMode ? 'dark' : ''}>
        <BrowserRouter future={{ v7_relativeSplatPath: true, v7_startTransition: true }}>
          <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100 dark:from-dark-900 dark:to-gray-900 text-gray-900 dark:text-gray-100 transition-colors duration-300">
            <BeeSwarm />
            <Navbar />
            <main className="container mx-auto px-4 py-8">
              <AnimatedRoutes />
            </main>
            <Toaster 
              position="bottom-right"
              toastOptions={{
                className: 'dark:bg-dark-800 dark:text-white',
                duration: 4000,
              }}
            />
          </div>
        </BrowserRouter>
      </div>
    </ThemeContext.Provider>
  )
}

export default App
