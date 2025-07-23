import React from 'react';
import { useNavigate } from 'react-router-dom';

interface GameCardProps {
  title: string;
  description: string;
  icon: string;
  path: string;
  players: number;
  isMultiplayer?: boolean;
}

const GameCard: React.FC<GameCardProps> = ({ 
  title, 
  description, 
  icon, 
  path, 
  players, 
  isMultiplayer = true 
}) => {
  const navigate = useNavigate();

  const handlePlay = () => {
    navigate(path);
  };

  const handleChallenge = () => {
    // TODO: Implement multiplayer challenge functionality
    console.log(`Challenge friends to play ${title}`);
  };

  return (
    <div className="bg-casino-purple/60 backdrop-blur-sm rounded-2xl p-6 border border-casino-gold/20 hover:border-casino-gold/40 transition-all duration-300 hover:shadow-lg hover:shadow-casino-gold/20 group">
      <div className="text-center">
        {/* Game Icon */}
        <div className="text-6xl mb-4 group-hover:scale-110 transition-transform duration-300">
          {icon}
        </div>
        
        {/* Game Title */}
        <h3 className="text-casino-gold font-bold text-xl mb-2">{title}</h3>
        
        {/* Game Description */}
        <p className="text-gray-300 text-sm mb-4">{description}</p>
        
        {/* Player Count */}
        <div className="text-casino-gold/70 text-sm mb-4">
          {players} {players === 1 ? 'Player' : 'Players'}
        </div>
        
        {/* Action Buttons */}
        <div className="space-y-3">
          <button
            onClick={handlePlay}
            className="w-full bg-casino-gold text-casino-dark font-bold py-3 px-6 rounded-xl hover:bg-casino-gold/80 transition-colors duration-200 transform hover:scale-105"
          >
            Play Now
          </button>
          
          {isMultiplayer && (
            <button
              onClick={handleChallenge}
              className="w-full bg-transparent border-2 border-casino-gold text-casino-gold font-bold py-3 px-6 rounded-xl hover:bg-casino-gold/20 transition-all duration-200"
            >
              Challenge Friends
            </button>
          )}
        </div>
      </div>
    </div>
  );
};

export default GameCard; 