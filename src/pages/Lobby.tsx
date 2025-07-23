import React, { useState, useEffect } from 'react';
import GameCard from '../components/GameCard';
import Avatar from '../components/Avatar';

interface LobbyProps {
  user: any;
  coins: number;
}

interface LeaderboardEntry {
  id: number;
  name: string;
  avatar: string;
  score: number;
  rank: number;
}

const Lobby: React.FC<LobbyProps> = ({ user, coins }) => {
  const [leaderboard, setLeaderboard] = useState<LeaderboardEntry[]>([
    { id: 1, name: "Alice", avatar: "👸", score: 2500, rank: 1 },
    { id: 2, name: "Bob", avatar: "🤴", score: 2200, rank: 2 },
    { id: 3, name: "Charlie", avatar: "🎭", score: 1900, rank: 3 },
    { id: 4, name: "Diana", avatar: "👑", score: 1800, rank: 4 },
    { id: 5, name: "Eve", avatar: "🦹", score: 1700, rank: 5 },
  ]);

  const games = [
    {
      title: "8 Ball Pool",
      description: "Classic billiards game with realistic physics",
      icon: "🎱",
      path: "/8ball",
      players: 2,
      isMultiplayer: true
    },
    {
      title: "Uno",
      description: "Fast-paced card game with special action cards",
      icon: "🃏",
      path: "/uno",
      players: 4,
      isMultiplayer: true
    },
    {
      title: "Chess",
      description: "Strategic board game for two players",
      icon: "♟️",
      path: "/chess",
      players: 2,
      isMultiplayer: true
    },
    {
      title: "Rock Paper Scissors",
      description: "Quick decision game with instant results",
      icon: "✂️",
      path: "/rps",
      players: 2,
      isMultiplayer: true
    }
  ];

  return (
    <div className="min-h-screen p-4">
      <div className="max-w-7xl mx-auto">
        {/* Welcome Section */}
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold text-casino-gold mb-4">
            Welcome to KashCasino! 🎰
          </h1>
          <p className="text-gray-300 text-lg">
            Choose your game and start playing with friends!
          </p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Game Rooms */}
          <div className="lg:col-span-2">
            <h2 className="text-2xl font-bold text-casino-gold mb-6">Game Rooms</h2>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {games.map((game, index) => (
                <GameCard
                  key={index}
                  title={game.title}
                  description={game.description}
                  icon={game.icon}
                  path={game.path}
                  players={game.players}
                  isMultiplayer={game.isMultiplayer}
                />
              ))}
            </div>
          </div>

          {/* Leaderboard */}
          <div className="lg:col-span-1">
            <div className="bg-casino-purple/60 backdrop-blur-sm rounded-2xl p-6 border border-casino-gold/20">
              <h2 className="text-2xl font-bold text-casino-gold mb-6">Leaderboard</h2>
              <div className="space-y-4">
                {leaderboard.map((entry) => (
                  <div key={entry.id} className="flex items-center space-x-3 p-3 bg-casino-dark/40 rounded-lg">
                    <div className="text-casino-gold font-bold text-lg w-8">
                      #{entry.rank}
                    </div>
                    <div className="text-2xl">{entry.avatar}</div>
                    <div className="flex-1">
                      <div className="text-white font-medium">{entry.name}</div>
                      <div className="text-casino-gold/70 text-sm">{entry.score} points</div>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Online Players */}
            <div className="bg-casino-purple/60 backdrop-blur-sm rounded-2xl p-6 border border-casino-gold/20 mt-6">
              <h3 className="text-xl font-bold text-casino-gold mb-4">Online Players</h3>
              <div className="flex flex-wrap gap-2">
                {leaderboard.slice(0, 8).map((player) => (
                  <div key={player.id} className="relative">
                    <div className="w-12 h-12 rounded-full bg-casino-gold/20 flex items-center justify-center text-2xl">
                      {player.avatar}
                    </div>
                    <div className="absolute -bottom-1 -right-1 w-4 h-4 bg-green-500 rounded-full border-2 border-casino-dark"></div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>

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
  );
};

export default Lobby; 