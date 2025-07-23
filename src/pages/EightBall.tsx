import React, { useState } from 'react';
import Avatar from '../components/Avatar';

interface EightBallProps {
  user: any;
}

const EightBall: React.FC<EightBallProps> = ({ user }) => {
  const [gameState, setGameState] = useState<'waiting' | 'playing' | 'finished'>('waiting');
  const [players, setPlayers] = useState([
    { id: 1, name: 'You', avatar: '🎱', score: 0, isCurrentTurn: true },
    { id: 2, name: 'Opponent', avatar: '🎱', score: 0, isCurrentTurn: false }
  ]);

  const handleStartGame = () => {
    setGameState('playing');
  };

  const handleTakeShot = () => {
    // TODO: Implement actual game logic
    console.log('Taking a shot!');
  };

  return (
    <div className="min-h-screen p-4">
      <div className="max-w-6xl mx-auto">
        {/* Game Header */}
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold text-casino-gold mb-4">8 Ball Pool 🎱</h1>
          <p className="text-gray-300">Classic billiards game with realistic physics</p>
        </div>

        {/* Game Status */}
        <div className="bg-casino-purple/60 backdrop-blur-sm rounded-2xl p-6 border border-casino-gold/20 mb-8">
          <div className="flex justify-between items-center">
            <div className="text-casino-gold font-bold text-lg">
              Status: {gameState === 'waiting' ? 'Waiting for players...' : 
                       gameState === 'playing' ? 'Game in progress' : 'Game finished'}
            </div>
            <div className="text-casino-gold">
              Room: #8BALL-{Math.floor(Math.random() * 1000)}
            </div>
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Game Board */}
          <div className="lg:col-span-2">
            <div className="bg-green-800 rounded-2xl p-8 border-4 border-casino-gold/30 relative overflow-hidden">
              {/* Pool Table */}
              <div className="bg-green-600 rounded-xl p-4 h-96 flex items-center justify-center relative">
                {/* Pool Balls Placeholder */}
                <div className="grid grid-cols-4 gap-2">
                  {Array.from({ length: 16 }, (_, i) => (
                    <div
                      key={i}
                      className={`w-8 h-8 rounded-full border-2 border-white ${
                        i === 0 ? 'bg-white' : 
                        i === 8 ? 'bg-black' : 
                        i % 2 === 0 ? 'bg-red-500' : 'bg-yellow-500'
                      }`}
                    />
                  ))}
                </div>
                
                {/* Cue Stick */}
                <div className="absolute bottom-4 right-4 w-2 h-32 bg-brown-600 transform rotate-45"></div>
              </div>

              {/* Game Controls */}
              <div className="mt-6 flex justify-center space-x-4">
                <button
                  onClick={handleTakeShot}
                  disabled={gameState !== 'playing'}
                  className="bg-casino-gold text-casino-dark font-bold py-3 px-6 rounded-xl hover:bg-casino-gold/80 transition-colors duration-200 disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  Take Shot
                </button>
                <button className="bg-transparent border-2 border-casino-gold text-casino-gold font-bold py-3 px-6 rounded-xl hover:bg-casino-gold/20 transition-all duration-200">
                  View Rules
                </button>
              </div>
            </div>
          </div>

          {/* Player Info */}
          <div className="lg:col-span-1">
            <div className="space-y-6">
              {/* Players */}
              {players.map((player) => (
                <div
                  key={player.id}
                  className={`bg-casino-purple/60 backdrop-blur-sm rounded-2xl p-6 border ${
                    player.isCurrentTurn ? 'border-casino-gold' : 'border-casino-gold/20'
                  }`}
                >
                  <div className="flex items-center space-x-4">
                    <div className="text-3xl">{player.avatar}</div>
                    <div className="flex-1">
                      <div className="text-white font-bold">{player.name}</div>
                      <div className="text-casino-gold">Score: {player.score}</div>
                      {player.isCurrentTurn && (
                        <div className="text-casino-green text-sm font-bold">Current Turn</div>
                      )}
                    </div>
                  </div>
                </div>
              ))}

              {/* Game Actions */}
              <div className="bg-casino-purple/60 backdrop-blur-sm rounded-2xl p-6 border border-casino-gold/20">
                <h3 className="text-xl font-bold text-casino-gold mb-4">Game Actions</h3>
                <div className="space-y-3">
                  <button
                    onClick={handleStartGame}
                    disabled={gameState !== 'waiting'}
                    className="w-full bg-casino-gold text-casino-dark font-bold py-3 px-6 rounded-xl hover:bg-casino-gold/80 transition-colors duration-200 disabled:opacity-50"
                  >
                    Start Game
                  </button>
                  <button className="w-full bg-transparent border-2 border-casino-gold text-casino-gold font-bold py-3 px-6 rounded-xl hover:bg-casino-gold/20 transition-all duration-200">
                    Invite Friends
                  </button>
                  <button className="w-full bg-transparent border-2 border-casino-red text-casino-red font-bold py-3 px-6 rounded-xl hover:bg-casino-red/20 transition-all duration-200">
                    Surrender
                  </button>
                </div>
              </div>

              {/* Game Rules */}
              <div className="bg-casino-purple/60 backdrop-blur-sm rounded-2xl p-6 border border-casino-gold/20">
                <h3 className="text-xl font-bold text-casino-gold mb-4">Rules</h3>
                <div className="text-gray-300 text-sm space-y-2">
                  <p>• Pot all your balls, then the 8-ball to win</p>
                  <p>• Solids and stripes are assigned randomly</p>
                  <p>• Fouls give your opponent ball-in-hand</p>
                  <p>• Scratch on 8-ball is an automatic loss</p>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default EightBall; 