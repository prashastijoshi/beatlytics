import { useEffect, useState } from 'react'
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell } from 'recharts'
import axios from 'axios'
import { API_URL } from '../config'

const COLORS = ['#1DB954', '#9B59B6', '#3498DB', '#E74C3C', '#F39C12', '#1ABC9C', '#E67E22', '#E91E63']

export default function GenreChart({ spotifyId, timeRange }) {
  const [genres, setGenres] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    axios.get(`${API_URL}/analytics/top-genres/${spotifyId}?time_range=${timeRange}&limit=8`)
      .then(res => { setGenres(res.data); setLoading(false) })
      .catch(() => setLoading(false))
  }, [spotifyId, timeRange])

  return (
    <div className="bg-white/5 border border-white/10 rounded-2xl p-6">
      <h3 className="text-lg font-bold mb-4 text-blue-400">🎸 Top Genres</h3>
      {loading ? (
        <div className="text-gray-500 animate-pulse">Loading...</div>
      ) : (
        <ResponsiveContainer width="100%" height={250}>
          <BarChart data={genres} layout="vertical">
            <XAxis type="number" hide />
            <YAxis type="category" dataKey="genre" width={100} tick={{ fill: '#9CA3AF', fontSize: 12 }} />
            <Tooltip
              contentStyle={{ background: '#111', border: '1px solid #333', borderRadius: 8 }}
              labelStyle={{ color: '#fff' }}
            />
            <Bar dataKey="count" radius={[0, 6, 6, 0]}>
              {genres.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      )}
    </div>
  )
}