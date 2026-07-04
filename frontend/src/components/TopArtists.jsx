import { useEffect, useState } from 'react'
import { motion } from 'framer-motion'
import axios from 'axios'
import { API_URL } from '../config'

export default function TopArtists({ spotifyId, timeRange }) {
  const [artists, setArtists] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    axios.get(`${API_URL}/analytics/top-artists/${spotifyId}?time_range=${timeRange}&limit=10`)
      .then(res => { setArtists(res.data); setLoading(false) })
      .catch(() => setLoading(false))
  }, [spotifyId, timeRange])

  return (
    <div className="bg-white/5 border border-white/10 rounded-2xl p-6">
      <h3 className="text-lg font-bold mb-4 text-purple-400">🎤 Top Artists</h3>
      {loading ? (
        <div className="text-gray-500 animate-pulse">Loading...</div>
      ) : (
        <div className="space-y-3">
          {artists.map((artist, i) => (
            <motion.div
              key={artist.id}
              className="flex items-center gap-3"
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: i * 0.05 }}
            >
              <span className="text-gray-600 text-sm w-5">{i + 1}</span>
              {artist.image_url ? (
                <img
                  src={artist.image_url}
                  alt={artist.name}
                  className="w-10 h-10 rounded-full object-cover"
                />
              ) : (
                <div className="w-10 h-10 rounded-full bg-purple-500/20 flex items-center justify-center text-purple-400 text-lg">🎤</div>
              )}
              <div className="flex-1 min-w-0">
                <div className="font-medium text-sm truncate">{artist.name}</div>
                <div className="text-gray-500 text-xs truncate">
                  {artist.genres?.slice(0, 2).join(', ')}
                </div>
              </div>
            </motion.div>
          ))}
        </div>
      )}
    </div>
  )
}