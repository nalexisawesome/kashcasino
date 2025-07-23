'use client'

import { useState } from 'react'
import { useRouter } from 'next/navigation'
import GameCard from './GameCard'
import Leaderboard from './Leaderboard'

interface DashboardProps {
  user: any
  coins: number
}

interface LeaderboardEntry {
  id: number
  name: string
  avatar: string
  score: number
  rank: number
}

export default function Dashboard({ user, coins }: DashboardProps) {
  const [activeTab, setActiveTab] = useState<'games' | 'leaderboard'>('games')
  const router = useRouter()

  const [leaderboard] = useState<LeaderboardEntry[]>([
    { id: 1, name: "Alice", avatar: "👸", score: 2500, rank: 1 },
    { id: 2, name: "Bob", avatar: "🤴", score: 2200, rank: 2 },
    { id: 3, name: "Charlie", avatar: "🎭", score: 1900, rank: 3 },
    { id: 4, name: "Diana", avatar: "👑", score: 1800, rank: 4 },
    { id: 5, name: "Eve", avatar: "🦹", score: 1700, rank: 5 },
  ])

  const games = [
    {
      title: "8 Ball Pool",
      description: "Classic billiards game with realistic physics",
      icon: "🎱",
      path: "/game/8ball",
      players: 2,
      isMultiplayer: true
    },
    {
      title: "Uno",
      description: "Fast-paced card game with special action cards",
      icon: "🃏",
      path: "/game/uno",
      players: 4,
      isMultiplayer: true
    },
    {
      title: "Chess",
      description: "Strategic board game for two players",
      icon: "♟️",
      path: "/game/chess",
      players: 2,
      isMultiplayer: true
    },
    {
      title: "Rock Paper Scissors",
      description: "Quick decision game with instant results",
      icon: "✂️",
      path: "/game/rps",
      players: 2,
      isMultiplayer: true
    }
  ]

  const handleChallenge = (gameTitle: string) => {
    // TODO: Implement multiplayer challenge functionality
    console.log(`Challenge friends to play ${gameTitle}`)
    alert(`Challenge sent for ${gameTitle}!`)
  }

  return (
    <div className="min-h-screen p-4">
      <div className="max-w-7xl mx-auto">
        {/* Welcome Section */}
        <div className="text-center mb-8">
          <h1 className="text-3xl font-bold text-casino-gold mb-4">
            Welcome to KashCasino! 🎰
          </h1>
          <p className="text-gray-300">
            Choose your game and start playing with friends!
          </p>
        </div>

        {/* Tab Navigation */}
        <div className="flex justify-center mb-8">
          <div className="bg-casino-purple/60 backdrop-blur-sm rounded-xl p-1 border border-casino-gold/20">
            <button
              onClick={() => setActiveTab('games')}
              className={`px-6 py-2 rounded-lg transition-all duration-200 ${
                activeTab === 'games'
                  ? 'bg-casino-gold text-casino-dark font-bold'
                  : 'text-casino-gold hover:bg-casino-gold/20'
              }`}
            >
              Games
            </button>
            <button
              onClick={() => setActiveTab('leaderboard')}
              className={`px-6 py-2 rounded-lg transition-all duration-200 ${
                activeTab === 'leaderboard'
                  ? 'bg-casino-gold text-casino-dark font-bold'
                  : 'text-casino-gold hover:bg-casino-gold/20'
              }`}
            >
              Leaderboard
            </button>
          </div>
        </div>

        {/* Content */}
        {activeTab === 'games' ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
            {games.map((game, index) => (
              <GameCard
                key={index}
                title={game.title}
                description={game.description}
                icon={game.icon}
                path={game.path}
                players={game.players}
                isMultiplayer={game.isMultiplayer}
                onChallenge={() => handleChallenge(game.title)}
              />
            ))}
          </div>
        ) : (
          <Leaderboard entries={leaderboard} />
        )}

        {/* Casino Atmosphere */}
        <div className="mt-8 text-center">
          <div className="inline-flex items-center space-x-2 bg-casino-gold/20 rounded-full px-6 py-3 border border-casino-gold/30">
            <span className="text-casino-gold">🎰</span>
            <span className="text-casino-gold font-medium">Casino is open 24/7!</span>
            <span className="text-casino-gold">🎰</span>
          </div>
        </div>
      </div>
    </div>
  )
} 