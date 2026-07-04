import { useEffect, useState } from 'react'
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer } from 'recharts'
import axios from 'axios'
import { API_URL } from '../config'

export default function ListeningActivity({ spotifyId }) {
  const [data, setData] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    axios.get(`${API_URL}/analytics/listening-activity/${spotifyId}`)
      .then(res => { setData(res.data.by_hour); setLoading(false) })
      .catch(() => setLoading(false))
  }, [spotifyId])

  const formatted = data.map(d => ({
    hour: `${d.hour}:00`,
    plays: d.plays
  }))

  return (
    <div className="bg-white/5 border border-white/10 rounded-2xl p-6">
      <h3 className="text-lg font-bold mb-4 text-yellow-400">⏰ Listening by Hour</h3>
      {loading ? (
        <div className="text-gray-500 animate-pulse">Loading...</div>
      ) : data.length === 0 ? (
        <div className="text-gray-500 text-sm">Not enough data yet. Listen to more music!</div>
      ) : (
        <ResponsiveContainer width="100%" height={250}>
          <BarChart data={formatted}>
            <XAxis dataKey="hour" tick={{ fill: '#9CA3AF', fontSize: 10 }} />
            <YAxis hide />
            <Tooltip
              contentStyle={{ background: '#111', border: '1px solid #333', borderRadius: 8 }}
              labelStyle={{ color: '#fff' }}
            />
            <Bar dataKey="plays" fill="#F59E0B" radius={[4, 4, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      )}
    </div>
  )
}