'use client'

interface LeaderboardEntry {
  id: number
  name: string
  avatar: string
  score: number
  rank: number
}

interface LeaderboardProps {
  entries: LeaderboardEntry[]
}

export default function Leaderboard({ entries }: LeaderboardProps) {
  return (
    <div className="max-w-2xl mx-auto">
      <div className="bg-casino-purple/60 backdrop-blur-sm rounded-2xl p-6 border border-casino-gold/20">
        <h2 className="text-2xl font-bold text-casino-gold mb-6 text-center">Top Players</h2>
        
        <div className="space-y-4">
          {entries.map((entry) => (
            <div key={entry.id} className="flex items-center space-x-3 p-3 bg-casino-dark/40 rounded-lg hover:bg-casino-dark/60 transition-colors">
              {/* Rank */}
              <div className="text-casino-gold font-bold text-lg w-8">
                #{entry.rank}
              </div>
              
              {/* Avatar */}
              <div className="text-2xl">{entry.avatar}</div>
              
              {/* Player Info */}
              <div className="flex-1">
                <div className="text-white font-medium">{entry.name}</div>
                <div className="text-casino-gold/70 text-sm">{entry.score.toLocaleString()} coins</div>
              </div>
              
              {/* Trophy for top 3 */}
              {entry.rank <= 3 && (
                <div className="text-2xl">
                  {entry.rank === 1 ? '🥇' : entry.rank === 2 ? '🥈' : '🥉'}
                </div>
              )}
            </div>
          ))}
        </div>
        
        {/* Stats */}
        <div className="mt-6 pt-6 border-t border-casino-gold/20">
          <div className="grid grid-cols-2 gap-4 text-center">
            <div>
              <div className="text-casino-gold font-bold text-lg">{entries.length}</div>
              <div className="text-gray-400 text-sm">Total Players</div>
            </div>
            <div>
              <div className="text-casino-gold font-bold text-lg">
                {Math.max(...entries.map(e => e.score)).toLocaleString()}
              </div>
              <div className="text-gray-400 text-sm">Highest Score</div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
} 