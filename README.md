# 🏋️ FitBuddy RPG — AI-Powered Fitness Consistency System
### Google Cloud "Build with AI — Agentic Premier League" Hackathon | Challenge 2

---

## 🎯 Problem Statement

**Challenge 2:** *"Build a system that helps users stay consistent with fitness goals. Focus on tracking, motivation, and adaptive suggestions."*

Most fitness apps fail because they treat users like data points. FitBuddy RPG solves the **consistency problem** by turning fitness into an **RPG game** — where every workout earns XP, every streak unlocks powers, and a real AI coach adapts to your progress in real time.

---

## 🚀 What is FitBuddy RPG?

FitBuddy RPG is a **gamified fitness tracking web app** powered by **Google Gemini 2.0 Flash**. It combines:
- 🤖 An **AI fitness coach** (Gemini-powered) that gives personalized, adaptive workout plans
- 🎮 A full **RPG progression system** — XP, levels, badges, boss battles
- 📊 **Visual progress tracking** with weekly charts
- 🎡 A **spin wheel** for random workout challenges
- 🏆 A **leaderboard** to compete with friends
- 🛒 A **power-up shop** to spend earned coins
- 💬 A **ChatGPT-style AI chat** for real-time fitness advice

---

## 🧠 AI / Gemini Integration

| Feature | Gemini Role |
|---|---|
| **Daily Check-in** | Gemini analyzes mood + energy → generates adaptive tip |
| **AI Chat Coach** | Full conversational fitness assistant (streaming responses) |
| **Workout Generator** | Generates personalized workout plan based on level + goals |
| **Progress Analysis** | Analyzes weekly data → gives smart recovery/push recommendations |

- **Model Used:** `gemini-2.0-flash`
- **SDK:** `google-generativeai==0.5.4`
- **Approach:** Agentic — Gemini doesn't just answer, it adapts suggestions based on user history, streak, level, and mood data

---

## 🎮 Game Features (Gamification System)

### RPG Progression
- **XP & Levels** — Earn XP for every check-in, workout, boss kill
- **Coins** — Earn coins to spend in the shop
- **Streak System** — Consecutive day streaks multiply XP rewards
- **15+ Badges** — Unlock achievements (First Step, Week Warrior, Boss Slayer, etc.)

### Boss Battle System
- Daily bosses appear (Couch Potato → Laziness Dragon → Procrastination Titan)
- Defeat bosses by completing workouts → earn massive XP + coins
- Boss HP scales with your level for balanced challenge

### Spin Wheel
- Animated spinning wheel with random workout challenges
- Challenges range from "20 pushups" to "5km run"
- Rewards XP + coins on completion

### Power-Up Shop
- Buy XP Boosts, Streak Shields, Energy Drinks, Lucky Charms
- Avatar Shop — unlock profile avatars with coins

### Daily Missions
- 3 random missions per day (e.g., "Log 3 workouts", "Chat with FitBuddy")
- Bonus XP on mission completion

### Leaderboard
- Simulated leaderboard with your rank
- Motivates competitive consistency

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────┐
│                   Streamlit Frontend                 │
│  (12 pages: Home, Check-in, Boss, Workout, Spin,    │
│   Shop, Chat, Progress, Missions, Badges, Settings) │
└──────────────────────┬──────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────┐
│              gemini_agent.py (AI Layer)              │
│  - chat_with_fitbuddy()                             │
│  - generate_workout_plan()                          │
│  - generate_adaptive_tip()                          │
│  - analyze_progress()                               │
└──────────────────────┬──────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────┐
│              Google Gemini 2.0 Flash API             │
│              (via google-generativeai SDK)           │
└─────────────────────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────┐
│                   utils.py (Data Layer)              │
│  - load_data / save_data → user_data.json           │
│  - calculate_streak()                               │
│  - add_xp() / check_and_award_badges()             │
│  - get_weekly_data() / get_daily_missions()         │
└─────────────────────────────────────────────────────┘
```

---

## 📁 Project Structure

```
fitbuddy-rpg/
├── app.py                  # Main Streamlit app (~900 lines, 12 pages)
├── gemini_agent.py         # All Gemini AI interactions
├── utils.py                # Game logic, data persistence, badges
├── requirements.txt        # Python dependencies
├── Dockerfile              # Container config for Cloud Run
├── .dockerignore           # Excludes .env, venv, cache
└── README.md               # This file
```

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| **Frontend** | Streamlit 1.32.0 |
| **AI / LLM** | Google Gemini 2.0 Flash |
| **Charts** | Plotly 5.20.0 |
| **Data** | Pandas 2.2.1 + JSON persistence |
| **Runtime** | Python 3.11 |
| **Deployment** | Google Cloud Run (Docker container) |
| **Config** | python-dotenv |

---

## 📦 Dependencies

```
streamlit==1.32.0
google-generativeai==0.5.4
plotly==5.20.0
pandas==2.2.1
python-dotenv==1.0.1
```

---

## 🚀 How to Run Locally

### 1. Clone / Extract the project
```bash
unzip fitbuddy-deploy.zip -d fitbuddy
cd fitbuddy
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Set environment variables
Create a `.env` file:
```
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-2.0-flash
```

### 4. Run the app
```bash
streamlit run app.py
```
Open → `http://localhost:8501`

---

## ☁️ Deploy to Google Cloud Run

```bash
gcloud run deploy fitbuddy-rpg \
  --source . \
  --region=us-central1 \
  --allow-unauthenticated \
  --port=8080 \
  --set-env-vars="GEMINI_API_KEY=YOUR_KEY,GEMINI_MODEL=gemini-2.0-flash" \
  --project=YOUR_PROJECT_ID
```

---

## � Live Demo

**👉 https://fitbuddy-rpg-182744661387.us-central1.run.app**

*(Deployed on Google Cloud Run — us-central1)*

---

## �🎬 App Walkthrough

| Screen | Description |
|---|---|
| **Onboarding** | First-time setup — enter name, set fitness goal, pick avatar |
| **Home Dashboard** | XP bar, streak, coins, daily missions overview, adaptive AI tip |
| **Daily Check-in** | Log mood + energy → Gemini generates personalized advice |
| **Boss Battle** | Fight daily boss by completing a Gemini-generated workout |
| **Workout Generator** | AI creates full workout plan based on your level |
| **Spin Wheel** | Animated wheel spins random challenge |
| **Power-Up Shop** | Spend coins on boosts and avatars |
| **AI Chat** | ChatGPT-style conversation with FitBuddy coach |
| **Progress** | Weekly bar chart of workout frequency |
| **Missions** | 3 daily missions with progress tracking |
| **Badges** | Badge collection with lock/unlock status |
| **Leaderboard** | Ranked board with your position |

---

## 💡 Key Innovation

> Most fitness apps track. FitBuddy **adapts**.

The Gemini agent doesn't give generic tips — it receives your **streak, level, recent mood, energy levels, and workout history** as context, then generates advice specifically calibrated for where you are today. Low energy day? It suggests active recovery. High energy + long streak? It pushes you harder. This is **true agentic AI** — not a chatbot wrapper.

---

## 👨‍💻 Developer

**Abhishek Dodiya**
GitHub: [github.com/abhi14dodiya](https://github.com/abhi14dodiya)

---

*Built for Google Cloud "Build with AI — Agentic Premier League" Hackathon 2026*
