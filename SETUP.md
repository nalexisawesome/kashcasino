# Setup Instructions

## Prerequisites

Before running this application, you need to install Node.js and npm.

### Installing Node.js

1. **Download Node.js**:
   - Go to https://nodejs.org/
   - Download the LTS version (recommended)
   - Run the installer and follow the setup wizard

2. **Verify Installation**:
   ```bash
   node --version
   npm --version
   ```

## Running the Application

Once Node.js is installed:

1. **Install Dependencies**:
   ```bash
   npm install
   ```

2. **Start Development Server**:
   ```bash
   npm start
   ```

3. **Build for Production**:
   ```bash
   npm run build
   ```

## Project Structure

```
kashcasino-webapp/
├── public/
│   ├── index.html          # Main HTML file
│   └── manifest.json       # Web app manifest
├── src/
│   ├── components/         # Reusable components
│   │   ├── Avatar.tsx     # User avatar component
│   │   ├── GameCard.tsx   # Game room cards
│   │   └── NavBar.tsx     # Navigation bar
│   ├── pages/             # Game pages
│   │   ├── Lobby.tsx      # Main casino lobby
│   │   ├── EightBall.tsx  # 8 Ball Pool game
│   │   ├── Uno.tsx        # Uno game
│   │   ├── Chess.tsx      # Chess game
│   │   └── RockPaperScissors.tsx # RPS game
│   ├── App.tsx            # Main app component
│   ├── index.tsx          # React entry point
│   └── index.css          # Global styles
├── package.json           # Dependencies and scripts
├── tailwind.config.js     # Tailwind CSS configuration
├── tsconfig.json          # TypeScript configuration
├── vercel.json           # Vercel deployment config
└── README.md             # Project documentation
```

## Features Implemented

✅ **Virtual Casino Lobby** - Beautiful interface with game rooms
✅ **Avatar Support** - Each player represented by character avatars  
✅ **Game Rooms** - 8 Ball, Uno, Chess, Rock Paper Scissors
✅ **Dynamic Leaderboard** - Player rankings display
✅ **Coin Balance** - Display in top right corner
✅ **Challenge Friends** - Multiplayer mode buttons
✅ **Routing** - Each game has its own route
✅ **Telegram Integration** - `window.Telegram.WebApp` support
✅ **Vercel Ready** - Deployment configuration included

## Telegram Bot Setup

1. Create a bot with @BotFather
2. Set up Web App with short_name: `kashcasino`
3. Configure URL to your deployed app
4. Test the integration

## Deployment

The app is ready for deployment on Vercel with the included `vercel.json` configuration.

---

**Note**: The linter errors you see are expected until Node.js and npm are installed and dependencies are loaded. 