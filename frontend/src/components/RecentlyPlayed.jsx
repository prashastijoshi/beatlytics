import { useEffect, useState } from 'react'
import { motion } from 'framer-motion'
import axios from 'axios'
import { API_URL } from '../config'

export default function RecentlyPlayed({ spotifyId }) {
  const [tracks, setTracks] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    axios.get(`${API_URL}/analytics/recently-played/${spotifyId}?limit=20`)
      .then(res => { setTracks(res.data); setLoading(false) })
      .catch(() => setLoading(false))
  }, [spotifyId])

  return (
    <div className="bg-white/5 border border-white/10 rounded-2xl p-6">
      <h3 className="text-lg font-bold mb-4 text-pink-400">🕐 Recently Played</h3>
      {loading ? (
        <div className="text-gray-500 animate-pulse">Loading...</div>
      ) : (
        <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-5 gap-4">
          {tracks.map((track, i) => (
            <motion.div
              key={`${track.id}-${i}`}
              className="flex flex-col items-center text-center gap-2"
              initial={{ opacity: 0, scale: 0.9 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ delay: i * 0.03 }}
            >
              <img
                src={track.album_art}
                alt={track.name}
                className="w-16 h-16 rounded-xl object-cover"
              />
              <span className="text-xs text-gray-400 truncate w-full">{track.name}</span>
            </motion.div>
          ))}
        </div>
      )}
    </div>
  )
}