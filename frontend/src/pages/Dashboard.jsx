// import { useEffect, useState } from 'react'
import { motion } from 'framer-motion'
import { useNavigate } from 'react-router-dom'
import axios from 'axios'
import { API_URL, TOKEN_KEY, SPOTIFY_ID_KEY } from '../config'
import TopTracks from '../components/TopTracks'
import TopArtists from '../components/TopArtists'
import GenreChart from '../components/GenreChart'
import ListeningActivity from '../components/ListeningActivity'
import RecentlyPlayed from '../components/RecentlyPlayed'
import { useEffect, useState, useCallback } from 'react'

export default function Dashboard() {
  const [spotifyId, setSpotifyId] = useState(null)
  const [profile, setProfile] = useState(null)
  const [timeRange, setTimeRange] = useState('medium_term')
  const [loading, setLoading] = useState(true)
  const [syncing, setSyncing] = useState(false)
  const navigate = useNavigate()

  useEffect(() => {
    // Get spotify_id from localStorage
    const id = localStorage.getItem(SPOTIFY_ID_KEY)
    if (!id) {
      navigate('/')
      return
    }
    setSpotifyId(id)
    setLoading(false)
  }, [])

  const handleSync = async () => {
  setSyncing(true)
  try {
    await axios.post(`${API_URL}/sync/trigger/${spotifyId}`)
    window.location.reload()
  } catch (e) {
    console.error(e)
  } finally {
    setSyncing(false)
  }
}

  const handleLogout = () => {
    localStorage.removeItem(TOKEN_KEY)
    localStorage.removeItem(SPOTIFY_ID_KEY)
    navigate('/')
  }

  const timeRangeLabels = {
    short_term: 'Last 4 Weeks',
    medium_term: 'Last 6 Months',
    long_term: 'All Time',
  }

  if (loading || !spotifyId) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-green-400 text-xl animate-pulse">Loading your music...</div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-[#0a0a0a] text-white">

      {/* Header */}
      <header className="border-b border-white/10 px-8 py-4 flex items-center justify-between sticky top-0 bg-[#0a0a0a]/80 backdrop-blur-md z-50">
        <h1 className="text-2xl font-bold bg-gradient-to-r from-green-400 to-purple-400 bg-clip-text text-transparent">
          🎵 Beatlytics
        </h1>

        {/* Time Range Selector */}
        <div className="flex gap-2">
          {Object.entries(timeRangeLabels).map(([value, label]) => (
            <button
              key={value}
              onClick={() => setTimeRange(value)}
              className={`px-4 py-2 rounded-full text-sm font-medium transition-all ${
                timeRange === value
                  ? 'bg-green-500 text-black'
                  : 'bg-white/10 text-gray-400 hover:bg-white/20'
              }`}
            >
              {label}
            </button>
          ))}
        </div>
        <button
            onClick={handleSync}
            disabled={syncing}
            className="text-sm px-4 py-2 rounded-full bg-white/10 hover:bg-white/20 text-gray-400 hover:text-white transition-all disabled:opacity-50"
            >
            {syncing ? '⏳ Syncing...' : '🔄 Sync'}
        </button>
        <button
          onClick={handleLogout}
          className="text-gray-500 hover:text-white text-sm transition-colors"
        >
          Logout
        </button>
      </header>

      {/* Main content */}
      <main className="max-w-7xl mx-auto px-8 py-10 space-y-10">

        {/* Welcome */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
        >
          <h2 className="text-4xl font-bold">Your Music Universe 🎧</h2>
          <p className="text-gray-500 mt-2">Here's what your listening data says about you.</p>
        </motion.div>

        {/* Top Tracks + Top Artists */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          <TopTracks spotifyId={spotifyId} timeRange={timeRange} />
          <TopArtists spotifyId={spotifyId} timeRange={timeRange} />
        </div>

        {/* Genre Chart + Listening Activity */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          <GenreChart spotifyId={spotifyId} timeRange={timeRange} />
          <ListeningActivity spotifyId={spotifyId} />
        </div>

        {/* Recently Played */}
        <RecentlyPlayed spotifyId={spotifyId} />

      </main>
    </div>
  )
}