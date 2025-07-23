import React, { useEffect, useState } from 'react';
import { Routes, Route } from 'react-router-dom';
import Lobby from './pages/Lobby';
import EightBall from './pages/EightBall';
import Uno from './pages/Uno';
import Chess from './pages/Chess';
import RockPaperScissors from './pages/RockPaperScissors';
import NavBar from './components/NavBar';

// Telegram Web App types
declare global {
  interface Window {
    Telegram: {
      WebApp: {
        ready: () => void;
        expand: () => void;
        close: () => void;
        MainButton: {
          text: string;
          color: string;
          textColor: string;
          isVisible: boolean;
          isActive: boolean;
          show: () => void;
          hide: () => void;
          enable: () => void;
          disable: () => void;
          onClick: (callback: () => void) => void;
        };
        BackButton: {
          isVisible: boolean;
          show: () => void;
          hide: () => void;
          onClick: (callback: () => void) => void;
        };
        initData: string;
        initDataUnsafe: {
          user?: {
            id: number;
            first_name: string;
            last_name?: string;
            username?: string;
            language_code?: string;
            is_premium?: boolean;
            added_to_attachment_menu?: boolean;
            allows_write_to_pm?: boolean;
            photo_url?: string;
          };
          chat_instance?: string;
          chat_type?: string;
          start_param?: string;
          can_send_after?: number;
          auth_date?: number;
          hash?: string;
        };
      };
    };
  }
}

function App() {
  const [user, setUser] = useState<any>(null);
  const [coins, setCoins] = useState(1000);

  useEffect(() => {
    // Initialize Telegram Web App
    if (window.Telegram?.WebApp) {
      window.Telegram.WebApp.ready();
      window.Telegram.WebApp.expand();
      
      // Get user data
      if (window.Telegram.WebApp.initDataUnsafe?.user) {
        setUser(window.Telegram.WebApp.initDataUnsafe.user);
      }
    }
  }, []);

  return (
    <div className="min-h-screen bg-gradient-to-br from-casino-dark via-casino-purple to-casino-blue">
      <NavBar user={user} coins={coins} />
      <Routes>
        <Route path="/" element={<Lobby user={user} coins={coins} />} />
        <Route path="/8ball" element={<EightBall user={user} />} />
        <Route path="/uno" element={<Uno user={user} />} />
        <Route path="/chess" element={<Chess user={user} />} />
        <Route path="/rps" element={<RockPaperScissors user={user} />} />
      </Routes>
    </div>
  );
}

export default App; 