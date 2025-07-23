'use client'

import { useState } from 'react'
import { useRouter } from 'next/navigation'
import Avatar from './Avatar'

interface NavigationProps {
  user: any
  coins: number
}

export default function Navigation({ user, coins }: NavigationProps) {
  const [activeTab, setActiveTab] = useState('home')
  const router = useRouter()

  const handleTabChange = (tab: string) => {
    setActiveTab(tab)
    // Handle navigation logic here
  }

  return (
    <nav className="bg-casino-dark/80 backdrop-blur-sm border-b border-casino-gold/20 sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between items-center h-16">
          {/* Left side - Logo and title */}
          <div className="flex items-center space-x-4">
            <h1 className="text-casino-gold font-bold text-xl">KashCasino</h1>
          </div>

          {/* Right side - User info and coins */}
          <div className="flex items-center space-x-4">
            {/* Coin balance */}
            <div className="bg-casino-gold/20 rounded-full px-4 py-2 border border-casino-gold/30">
              <div className="flex items-center space-x-2">
                <span className="text-casino-gold text-lg">🪙</span>
                <span className="text-casino-gold font-bold">{coins.toLocaleString()}</span>
              </div>
            </div>

            {/* User avatar and name */}
            {user && (
              <div className="flex items-center space-x-3">
                <Avatar user={user} size="sm" />
                <span className="text-white font-medium hidden sm:block">
                  {user.first_name} {user.last_name || ''}
                </span>
              </div>
            )}
          </div>
        </div>

        {/* Bottom navigation for mobile */}
        <div className="flex justify-around items-center py-2 border-t border-casino-gold/20">
          <button
            onClick={() => handleTabChange('home')}
            className={`flex flex-col items-center space-y-1 p-2 rounded-lg transition-colors ${
              activeTab === 'home' 
                ? 'text-casino-gold bg-casino-gold/20' 
                : 'text-gray-400 hover:text-casino-gold'
            }`}
          >
            <span className="text-xl">🏠</span>
            <span className="text-xs">Home</span>
          </button>

          <button
            onClick={() => handleTabChange('leaderboard')}
            className={`flex flex-col items-center space-y-1 p-2 rounded-lg transition-colors ${
              activeTab === 'leaderboard' 
                ? 'text-casino-gold bg-casino-gold/20' 
                : 'text-gray-400 hover:text-casino-gold'
            }`}
          >
            <span className="text-xl">🏆</span>
            <span className="text-xs">Leaderboard</span>
          </button>

          <button
            onClick={() => handleTabChange('profile')}
            className={`flex flex-col items-center space-y-1 p-2 rounded-lg transition-colors ${
              activeTab === 'profile' 
                ? 'text-casino-gold bg-casino-gold/20' 
                : 'text-gray-400 hover:text-casino-gold'
            }`}
          >
            <span className="text-xl">👤</span>
            <span className="text-xs">Profile</span>
          </button>
        </div>
      </div>
    </nav>
  )
} 