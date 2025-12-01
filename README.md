# Improv Battle - Day 10 Voice Agent Challenge

A voice-first improv game show powered by AI, built for the Murf AI Voice Agent Challenge.

## 🎭 About

Improv Battle is an interactive voice game where an AI host challenges you to perform improvised scenes. The host presents scenarios, listens to your performance, and provides real-time feedback with varied reactions.

## 🚀 Features

- **Voice-First Interaction**: Speak naturally with the AI host
- **Dynamic Scenarios**: 8 unique improv scenarios
- **Real-Time Feedback**: Get honest, varied reactions from the host
- **3-Round Game**: Complete structure with intro, performance, and closing
- **Beautiful UI**: Animated stage lights and real-time transcript

## 🛠️ Tech Stack

- **Frontend**: Next.js, React, TailwindCSS, Framer Motion
- **Backend**: Python, LiveKit Agents
- **Voice AI**: 
  - STT: Deepgram Nova-3
  - LLM: Google Gemini 2.0 Flash
  - TTS: Murf Falcon (fastest TTS API)
- **Real-time Communication**: LiveKit

## 📦 Installation

### Prerequisites

- Node.js 18+
- Python 3.9+
- pnpm
- uv (Python package manager)

### Setup

1. **Clone the repository**
```bash
git clone https://github.com/raghavbajpai16/Tenth_Task_Murf_AI.git
cd Tenth_Task_Murf_AI
```

2. **Backend Setup**
```bash
cd backend
uv sync
cp .env.example .env.local
# Add your API keys to .env.local:
# MURF_API_KEY=your_murf_api_key
# DEEPGRAM_API_KEY=your_deepgram_api_key
# GOOGLE_API_KEY=your_google_api_key
```

3. **Frontend Setup**
```bash
cd frontend
pnpm install
```

4. **Download Required Models**
```bash
cd backend
uv run python src/agent.py download-files
```

## 🎮 Running the Application

You need to run three components:

1. **LiveKit Server** (Terminal 1)
```bash
.\livekit-server.exe --dev
```

2. **Backend Agent** (Terminal 2)
```bash
cd backend
uv run python src/agent.py dev
```

3. **Frontend** (Terminal 3)
```bash
cd frontend
$env:LIVEKIT_API_KEY='devkey'
$env:LIVEKIT_API_SECRET='secret'
$env:NEXT_PUBLIC_LIVEKIT_URL='ws://localhost:7880'
pnpm run dev
```

4. **Open your browser** to `http://localhost:3000`

## 🎤 How to Play

1. Enter your name and click "START IMPROV BATTLE!"
2. Wait for the connection (status shows "READY")
3. Say "Hello" to start the game
4. The host will present a scenario
5. Improvise your scene
6. Say "End scene" when done
7. Get feedback and move to the next round
8. Complete 3 rounds for a full game!

## 📝 Example Scenarios

- "You are a time-travelling tour guide explaining modern smartphones to someone from the 1800s."
- "You are a barista who has to tell a customer that their latte is actually a portal to another dimension."
- "You are a librarian explaining to a dragon why they can't check out books without a library card."

## 🏆 Challenge Details

This project was built as part of the **Murf AI Voice Agent Challenge - Day 10**.

**Challenge**: Build a voice-first improv game show with:
- Single-player improv scenarios
- AI host with varied reactions
- Game state management
- Real-time voice interaction

## 📄 License

MIT License

## 🙏 Acknowledgments

- Built with [LiveKit Agents](https://docs.livekit.io/agents/)
- Powered by [Murf Falcon TTS](https://murf.ai/) - The fastest TTS API
- Part of the #MurfAIVoiceAgentsChallenge
