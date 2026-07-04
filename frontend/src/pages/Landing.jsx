import { useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { motion } from 'framer-motion'
import { API_URL, TOKEN_KEY, SPOTIFY_ID_KEY } from '../config'

export default function Landing() {
  const navigate = useNavigate()

  useEffect(() => {
    // Check if redirected back from Spotify with token
    const params = new URLSearchParams(window.location.search)
    const token = params.get('token')
    const spotifyId = params.get('spotify_id')

    if (token) {
      localStorage.setItem(TOKEN_KEY, token)
      const spotifyId = params.get('spotify_id')
      if (spotifyId) localStorage.setItem(SPOTIFY_ID_KEY, spotifyId)
      window.history.replaceState({}, '', '/')
      navigate('/dashboard')
    }
  }, [])

  const handleLogin = () => {
    window.location.href = `${API_URL}/auth/login`
  }

  return (
    <div className="min-h-screen flex flex-col items-center justify-center relative overflow-hidden">

      {/* Background gradient */}
      <div className="absolute inset-0 bg-gradient-to-br from-green-900/20 via-black to-purple-900/20" />

      {/* Animated circles */}
      <div className="absolute top-20 left-20 w-72 h-72 bg-green-500/10 rounded-full blur-3xl animate-pulse" />
      <div className="absolute bottom-20 right-20 w-96 h-96 bg-purple-500/10 rounded-full blur-3xl animate-pulse" />

      {/* Content */}
      <motion.div
        className="relative z-10 text-center px-6"
        initial={{ opacity: 0, y: 30 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.8 }}
      >
        {/* Logo */}
        <motion.div
          className="text-green-400 text-6xl mb-6"
          animate={{ rotate: [0, 5, -5, 0] }}
          transition={{ duration: 4, repeat: Infinity }}
        >
          🎵
        </motion.div>

        {/* Title */}
        <h1 className="text-6xl font-bold mb-4 bg-gradient-to-r from-green-400 to-purple-400 bg-clip-text text-transparent">
          Beatlytics
        </h1>

        {/* Tagline */}
        <p className="text-xl text-gray-400 mb-4">
          Your Spotify Wrapped. Anytime.
        </p>

        <p className="text-gray-500 mb-12 max-w-md mx-auto">
          Discover deep insights about your music taste, mood trends, and listening habits — powered by AI.
        </p>

        {/* Login button */}
        <motion.button
          onClick={handleLogin}
          className="bg-green-500 hover:bg-green-400 text-black font-bold px-10 py-4 rounded-full text-lg transition-all duration-200"
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
        >
          Continue with Spotify
        </motion.button>

        {/* Features */}
        <motion.div
          className="mt-20 grid grid-cols-3 gap-6 max-w-2xl mx-auto"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.5 }}
        >
          {[
            { icon: '📊', title: 'Deep Analytics', desc: 'Your listening habits visualized' },
            { icon: '🎁', title: 'Wrapped Anytime', desc: 'Daily, weekly, monthly, yearly' },
            { icon: '🤖', title: 'AI Insights', desc: 'Ask anything about your music' },
          ].map((f, i) => (
            <div key={i} className="bg-white/5 border border-white/10 rounded-2xl p-4 backdrop-blur-sm">
              <div className="text-3xl mb-2">{f.icon}</div>
              <div className="font-semibold text-sm">{f.title}</div>
              <div className="text-gray-500 text-xs mt-1">{f.desc}</div>
            </div>
          ))}
        </motion.div>
      </motion.div>
    </div>
  )
}