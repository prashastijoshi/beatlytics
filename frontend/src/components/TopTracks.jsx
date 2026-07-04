import { useEffect, useState } from 'react'
import { motion } from 'framer-motion'
import axios from 'axios'
import { API_URL } from '../config'

export default function TopTracks({ spotifyId, timeRange }) {
  const [tracks, setTracks] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    axios.get(`${API_URL}/analytics/top-tracks/${spotifyId}?time_range=${timeRange}&limit=10`)
      .then(res => { setTracks(res.data); setLoading(false) })
      .catch(() => setLoading(false))
  }, [spotifyId, timeRange])

  return (
    <div className="bg-white/5 border border-white/10 rounded-2xl p-6">
      <h3 className="text-lg font-bold mb-4 text-green-400">🎵 Top Tracks</h3>
      {loading ? (
        <div className="text-gray-500 animate-pulse">Loading...</div>
      ) : (
        <div className="space-y-3">
          {tracks.map((track, i) => (
            <motion.div
              key={track.id}
              className="flex items-center gap-3"
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: i * 0.05 }}
            >
              <span className="text-gray-600 text-sm w-5">{i + 1}</span>
              <img
                src={track.album_art}
                alt={track.name}
                className="w-10 h-10 rounded-lg object-cover"
              />
              <div className="flex-1 min-w-0">
                <div className="font-medium text-sm truncate">{track.name}</div>
              </div>
            </motion.div>
          ))}
        </div>
      )}
    </div>
  )
}