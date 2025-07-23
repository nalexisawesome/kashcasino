'use client'

interface WelcomeScreenProps {
  onStart: () => void
}

export default function WelcomeScreen({ onStart }: WelcomeScreenProps) {
  return (
    <div className="min-h-screen flex items-center justify-center p-4">
      <div className="text-center max-w-md mx-auto">
        {/* Casino Logo */}
        <div className="mb-8">
          <div className="text-8xl mb-4 animate-bounce">🎰</div>
          <h1 className="text-4xl font-bold text-casino-gold mb-2">KashCasino</h1>
          <p className="text-gray-300 text-lg">Where the fun never stops!</p>
        </div>

        {/* Welcome Message */}
        <div className="bg-casino-purple/60 backdrop-blur-sm rounded-2xl p-8 border border-casino-gold/20 mb-8">
          <h2 className="text-2xl font-bold text-casino-gold mb-4">Welcome to the Casino!</h2>
          <p className="text-gray-300 mb-6">
            Ready to play some exciting games? Choose from our collection of classic games
            and challenge your friends to multiplayer matches!
          </p>
          
          {/* Features List */}
          <div className="space-y-3 text-left">
            <div className="flex items-center space-x-3">
              <span className="text-casino-gold">🎱</span>
              <span className="text-gray-300">8 Ball Pool</span>
            </div>
            <div className="flex items-center space-x-3">
              <span className="text-casino-gold">🃏</span>
              <span className="text-gray-300">Uno Card Game</span>
            </div>
            <div className="flex items-center space-x-3">
              <span className="text-casino-gold">♟️</span>
              <span className="text-gray-300">Chess</span>
            </div>
            <div className="flex items-center space-x-3">
              <span className="text-casino-gold">✂️</span>
              <span className="text-gray-300">Rock Paper Scissors</span>
            </div>
          </div>
        </div>

        {/* Start Button */}
        <button
          onClick={onStart}
          className="bg-casino-gold text-casino-dark font-bold py-4 px-8 rounded-xl text-xl hover:bg-casino-gold/80 transition-all duration-300 transform hover:scale-105 animate-pulse"
        >
          Start Playing! 🎮
        </button>

        {/* Footer */}
        <div className="mt-8 text-casino-gold/60 text-sm">
          <p>Challenge friends • Win coins • Have fun!</p>
        </div>
      </div>
    </div>
  )
} 