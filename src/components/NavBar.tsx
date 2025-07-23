import React from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import Avatar from './Avatar';

interface NavBarProps {
  user: any;
  coins: number;
}

const NavBar: React.FC<NavBarProps> = ({ user, coins }) => {
  const navigate = useNavigate();
  const location = useLocation();

  const handleBack = () => {
    if (location.pathname !== '/') {
      navigate('/');
    }
  };

  return (
    <nav className="bg-casino-dark/80 backdrop-blur-sm border-b border-casino-gold/20 sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between items-center h-16">
          {/* Left side - Back button and title */}
          <div className="flex items-center space-x-4">
            {location.pathname !== '/' && (
              <button
                onClick={handleBack}
                className="text-casino-gold hover:text-white transition-colors duration-200"
              >
                <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" />
                </svg>
              </button>
            )}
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
      </div>
    </nav>
  );
};

export default NavBar; 