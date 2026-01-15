import React, { useState, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'

const BeeSwarm = () => {
  const [bees, setBees] = useState([])
  const [showSwarm, setShowSwarm] = useState(false)

  useEffect(() => {
    // Check if this is the first visit
    const hasVisited = sessionStorage.getItem('beeSwarmShown')
    if (!hasVisited) {
      setShowSwarm(true)
      sessionStorage.setItem('beeSwarmShown', 'true')
      
      // Generate bees
      const beeCount = 15
      const newBees = []
      for (let i = 0; i < beeCount; i++) {
        // Random angle for direction
        const angle = (Math.PI * 2 * i) / beeCount + (Math.random() - 0.5) * 0.5
        // Random distance from center (to edges)
        const distance = 800 + Math.random() * 400
        
        newBees.push({
          id: i,
          endX: Math.cos(angle) * distance,
          endY: Math.sin(angle) * distance,
          delay: Math.random() * 0.3,
          duration: 1.5 + Math.random() * 1,
          rotation: Math.random() * 360,
          size: 24 + Math.random() * 16
        })
      }
      setBees(newBees)
      
      // Hide swarm after animation
      setTimeout(() => {
        setShowSwarm(false)
      }, 3500)
    }
  }, [])

  if (!showSwarm) return null

  return (
    <AnimatePresence>
      <motion.div
        className="fixed inset-0 pointer-events-none z-50 overflow-hidden"
        initial={{ opacity: 1 }}
        exit={{ opacity: 0 }}
      >
        {bees.map((bee) => (
          <motion.div
            key={bee.id}
            className="absolute"
            style={{
              left: '50%',
              top: '50%',
              fontSize: bee.size,
              transform: 'translate(-50%, -50%)'
            }}
            initial={{ 
              x: 0, 
              y: 0, 
              scale: 0,
              rotate: 0,
              opacity: 1 
            }}
            animate={{ 
              x: bee.endX, 
              y: bee.endY, 
              scale: [0, 1.2, 1, 0.8],
              rotate: bee.rotation,
              opacity: [1, 1, 1, 0]
            }}
            transition={{
              duration: bee.duration,
              delay: bee.delay,
              ease: [0.25, 0.1, 0.25, 1]
            }}
          >
            🐝
          </motion.div>
        ))}
        
        {/* Center burst effect */}
        <motion.div
          className="absolute left-1/2 top-1/2 -translate-x-1/2 -translate-y-1/2"
          initial={{ scale: 0, opacity: 1 }}
          animate={{ scale: [0, 3, 0], opacity: [1, 0.5, 0] }}
          transition={{ duration: 0.8 }}
        >
          <div className="w-32 h-32 rounded-full bg-gradient-to-r from-yellow-400 to-orange-400 blur-xl" />
        </motion.div>
        
        {/* Honeycomb pattern */}
        <motion.div
          className="absolute left-1/2 top-1/2 -translate-x-1/2 -translate-y-1/2 text-8xl"
          initial={{ scale: 0, rotate: 0, opacity: 1 }}
          animate={{ scale: [0, 1.5, 0], rotate: 180, opacity: [1, 0.8, 0] }}
          transition={{ duration: 1 }}
        >
          🍯
        </motion.div>
      </motion.div>
    </AnimatePresence>
  )
}

export default BeeSwarm
