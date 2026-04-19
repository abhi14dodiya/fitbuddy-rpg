import streamlit as st
import plotly.graph_objects as go
import random
from datetime import date, datetime, timedelta
import json, time

from utils import (
    load_data, save_data, calculate_streak, add_xp,
    check_and_award_badges, get_random_quote, get_weekly_data,
    get_daily_missions
)
from gemini_agent import (
    chat_with_fitbuddy, generate_workout_plan,
    generate_adaptive_tip, analyze_progress
)

# ─────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="FitBuddy RPG ⚔️",
    page_icon="⚔️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
# MEGA CSS
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Fredoka+One&family=Nunito:wght@400;600;700;800;900&display=swap');

html, body, [class*="css"] { font-family:'Nunito',sans-serif; }

.stApp {
    background: linear-gradient(-45deg,#0d0221,#1a0533,#0d1b2a,#0a2342);
    background-size: 400% 400%;
    animation: bgShift 12s ease infinite;
}
@keyframes bgShift {
    0%{background-position:0% 50%}50%{background-position:100% 50%}100%{background-position:0% 50%}
}

.hero-banner {
    background: linear-gradient(135deg,#6e00ff,#c800ff,#ff006e,#ff6b00);
    background-size:300% 300%;
    animation:heroGrad 5s ease infinite, float 3s ease-in-out infinite;
    border-radius:24px; padding:28px 36px; text-align:center; margin-bottom:20px;
    box-shadow:0 0 60px rgba(200,0,255,0.5), 0 0 120px rgba(110,0,255,0.3);
    position:relative; overflow:hidden;
}
@keyframes heroGrad {
    0%{background-position:0% 50%}50%{background-position:100% 50%}100%{background-position:0% 50%}
}
@keyframes float { 0%,100%{transform:translateY(0)}50%{transform:translateY(-8px)} }
.hero-banner::before {
    content:'';position:absolute;top:-50%;left:-50%;width:200%;height:200%;
    background:radial-gradient(circle,rgba(255,255,255,0.1) 0%,transparent 70%);
    animation:spin 8s linear infinite;
}
@keyframes spin{from{transform:rotate(0)}to{transform:rotate(360deg)}}

.hero-title {
    font-family:'Fredoka One',cursive; font-size:3.8rem; color:#fff;
    text-shadow:0 0 20px #ff006e, 0 0 40px #c800ff, 3px 3px 0 rgba(0,0,0,0.3);
    animation:titlePulse 2s ease-in-out infinite; margin:0;
}
@keyframes titlePulse { 0%,100%{transform:scale(1)}50%{transform:scale(1.03)} }
.hero-sub { font-size:1.15rem; color:rgba(255,255,255,0.9); margin-top:8px; }

.stat-card {
    background:linear-gradient(135deg,rgba(255,255,255,0.1),rgba(255,255,255,0.04));
    backdrop-filter:blur(20px); border:1px solid rgba(255,255,255,0.15);
    border-radius:20px; padding:20px; text-align:center;
    box-shadow:0 8px 32px rgba(0,0,0,0.4); transition:all 0.3s ease;
    animation:slideUp 0.5s ease forwards;
}
.stat-card:hover { transform:translateY(-6px) scale(1.03); box-shadow:0 20px 50px rgba(200,0,255,0.3); }
@keyframes slideUp { from{opacity:0;transform:translateY(20px)} to{opacity:1;transform:translateY(0)} }
.stat-icon  { font-size:2.5rem; display:block; margin-bottom:6px; }
.stat-value { font-family:'Fredoka One',cursive; font-size:2rem; color:#fff; }
.stat-label { font-size:.82rem; color:rgba(255,255,255,0.65); }

.xp-bar-container {
    background:rgba(255,255,255,0.08); border-radius:50px; height:18px; overflow:hidden;
    border:1px solid rgba(255,255,255,0.12); margin:6px 0;
}
.xp-bar-fill {
    height:100%; border-radius:50px;
    background:linear-gradient(90deg,#ff006e,#c800ff,#6e00ff,#c800ff,#ff006e);
    background-size:300% 100%; animation:xpFlow 2s linear infinite;
    transition:width 1.2s cubic-bezier(0.25,0.46,0.45,0.94);
}
@keyframes xpFlow { 0%{background-position:0% 50%}100%{background-position:300% 50%} }

.boss-bar-container {
    background:rgba(255,0,0,0.15); border-radius:50px; height:26px; overflow:hidden;
    border:2px solid rgba(255,50,50,0.4); margin:8px 0;
}
.boss-bar-fill {
    height:100%; border-radius:50px;
    background:linear-gradient(90deg,#ff4500,#ff0000,#8b0000);
    animation:bossFlicker 0.5s ease-in-out infinite alternate; transition:width 0.8s ease;
}
@keyframes bossFlicker { 0%{opacity:0.8;filter:brightness(1)} 100%{opacity:1;filter:brightness(1.3)} }

.level-badge {
    display:inline-block; background:linear-gradient(135deg,#ff006e,#c800ff);
    color:#fff; font-family:'Fredoka One',cursive; font-size:0.9rem;
    padding:4px 14px; border-radius:50px; box-shadow:0 0 20px rgba(200,0,255,0.6);
    animation:levelGlow 2s ease-in-out infinite;
}
@keyframes levelGlow {
    0%,100%{box-shadow:0 0 20px rgba(200,0,255,0.6)}
    50%{box-shadow:0 0 40px rgba(200,0,255,0.9),0 0 60px rgba(255,0,110,0.4)}
}

.rank-badge {
    display:inline-block; padding:6px 18px; border-radius:50px;
    font-family:'Fredoka One',cursive; font-size:0.95rem;
    animation:rankPulse 1.5s ease-in-out infinite;
}
@keyframes rankPulse { 0%,100%{transform:scale(1)}50%{transform:scale(1.05)} }

.streak-display {
    font-family:'Fredoka One',cursive; font-size:3rem; color:#ffd200;
    text-shadow:0 0 20px #ff4500, 0 0 40px #ff4500; animation:firePulse 1s ease-in-out infinite;
}
@keyframes firePulse {
    0%,100%{text-shadow:0 0 20px #ff4500,0 0 40px #ff4500}
    50%{text-shadow:0 0 40px #ff0000,0 0 80px #ff0000,0 0 120px #ff6600}
}

.chat-user {
    background:linear-gradient(135deg,#6e00ff,#c800ff);
    border-radius:18px 18px 4px 18px; padding:12px 16px;
    margin:8px 0 8px 50px; color:#fff; font-size:.95rem;
    box-shadow:0 4px 20px rgba(200,0,255,0.3); animation:slideRight 0.3s ease;
}
.chat-bot {
    background:linear-gradient(135deg,rgba(255,255,255,0.1),rgba(255,255,255,0.05));
    border:1px solid rgba(255,255,255,0.2); border-radius:18px 18px 18px 4px;
    padding:12px 16px; margin:8px 50px 8px 0; color:#fff; font-size:.95rem;
    backdrop-filter:blur(10px); animation:slideLeft 0.3s ease;
}
@keyframes slideRight{from{opacity:0;transform:translateX(20px)}to{opacity:1;transform:translateX(0)}}
@keyframes slideLeft{from{opacity:0;transform:translateX(-20px)}to{opacity:1;transform:translateX(0)}}

.mascot {
    font-size:5rem; display:inline-block;
    animation:mascotBounce 1s ease-in-out infinite;
    filter:drop-shadow(0 0 20px rgba(200,0,255,0.8));
}
@keyframes mascotBounce {
    0%,100%{transform:translateY(0) rotate(0deg)}
    25%{transform:translateY(-15px) rotate(-5deg)}
    75%{transform:translateY(-8px) rotate(5deg)}
}

.quote-box {
    background:linear-gradient(135deg,rgba(110,0,255,0.2),rgba(200,0,255,0.1));
    border-left:4px solid #c800ff; border-radius:0 16px 16px 0;
    padding:16px 20px; margin:16px 0; color:rgba(255,255,255,0.9); font-style:italic;
    animation:quoteGlow 3s ease-in-out infinite;
}
@keyframes quoteGlow {
    0%,100%{box-shadow:0 0 5px rgba(200,0,255,0.2)}
    50%{box-shadow:0 0 25px rgba(200,0,255,0.5)}
}

.mission-card {
    background:linear-gradient(135deg,rgba(110,0,255,0.15),rgba(200,0,255,0.1));
    border:1px solid rgba(200,0,255,0.3); border-radius:16px;
    padding:14px 18px; margin:8px 0;
    display:flex; justify-content:space-between; align-items:center;
    transition:all 0.3s; animation:fadeIn 0.5s ease;
}
.mission-card:hover { background:linear-gradient(135deg,rgba(110,0,255,0.3),rgba(200,0,255,0.2)); transform:translateX(5px); }
.mission-card.done { background:linear-gradient(135deg,rgba(0,255,128,0.1),rgba(0,200,100,0.1)); border-color:rgba(0,255,128,0.4); opacity:0.75; }
@keyframes fadeIn{from{opacity:0}to{opacity:1}}

.badge-item {
    background:linear-gradient(135deg,rgba(255,165,0,0.2),rgba(255,215,0,0.1));
    border:1px solid rgba(255,215,0,0.4); border-radius:12px; padding:12px; text-align:center;
    animation:badgePop 0.4s cubic-bezier(0.175,0.885,0.32,1.275); transition:all 0.3s;
}
.badge-item:hover{transform:scale(1.08);box-shadow:0 0 30px rgba(255,215,0,0.4);}
@keyframes badgePop { 0%{transform:scale(0) rotate(-10deg);opacity:0} 100%{transform:scale(1) rotate(0);opacity:1} }

.powerup-card {
    background:linear-gradient(135deg,rgba(0,200,255,0.15),rgba(0,100,255,0.1));
    border:1px solid rgba(0,200,255,0.35); border-radius:16px; padding:16px; text-align:center;
    transition:all 0.3s; animation:powerupFloat 2s ease-in-out infinite;
}
.powerup-card:hover { transform:translateY(-8px) scale(1.05); box-shadow:0 0 40px rgba(0,200,255,0.5); }
@keyframes powerupFloat { 0%,100%{transform:translateY(0)}50%{transform:translateY(-5px)} }

.boss-card {
    background:linear-gradient(135deg,rgba(255,0,0,0.15),rgba(139,0,0,0.2));
    border:2px solid rgba(255,50,50,0.4); border-radius:20px; padding:24px; text-align:center;
    animation:bossAura 2s ease-in-out infinite; position:relative; overflow:hidden;
}
@keyframes bossAura {
    0%,100%{box-shadow:0 0 20px rgba(255,0,0,0.3)}
    50%{box-shadow:0 0 50px rgba(255,0,0,0.6),0 0 80px rgba(255,100,0,0.3)}
}

.celebration {
    background:linear-gradient(135deg,rgba(110,0,255,0.95),rgba(200,0,255,0.95));
    border-radius:24px; padding:32px; text-align:center;
    box-shadow:0 0 60px rgba(200,0,255,0.7);
    animation:celebPop 0.5s cubic-bezier(0.175,0.885,0.32,1.275); margin-bottom:20px;
}
@keyframes celebPop { 0%{transform:scale(0);opacity:0} 100%{transform:scale(1);opacity:1} }

.spin-result {
    background:linear-gradient(135deg,rgba(255,215,0,0.2),rgba(255,165,0,0.15));
    border:2px solid rgba(255,215,0,0.5); border-radius:20px; padding:20px; text-align:center;
    font-family:'Fredoka One',cursive; font-size:1.8rem;
    animation:spinResultPop 0.6s cubic-bezier(0.175,0.885,0.32,1.275);
    box-shadow:0 0 40px rgba(255,215,0,0.4);
}
@keyframes spinResultPop{
    0%{transform:scale(0) rotate(-180deg);opacity:0}
    100%{transform:scale(1) rotate(0);opacity:1}
}

.leaderboard-row {
    background:linear-gradient(135deg,rgba(255,255,255,0.07),rgba(255,255,255,0.03));
    border:1px solid rgba(255,255,255,0.1); border-radius:14px;
    padding:12px 18px; margin:6px 0;
    display:flex; justify-content:space-between; align-items:center; transition:all 0.2s;
}
.leaderboard-row:hover{transform:translateX(4px);border-color:rgba(200,0,255,0.3);}
.leaderboard-row.you {
    background:linear-gradient(135deg,rgba(200,0,255,0.2),rgba(110,0,255,0.15));
    border-color:rgba(200,0,255,0.5); box-shadow:0 0 20px rgba(200,0,255,0.2);
}

[data-testid="stSidebar"] {
    background:linear-gradient(180deg,#110027 0%,#0d001e 50%,#070014 100%) !important;
    border-right:1px solid rgba(200,0,255,0.2) !important;
}

.stButton>button {
    background:linear-gradient(135deg,#6e00ff,#c800ff) !important;
    color:white !important; border:none !important; border-radius:50px !important;
    font-family:'Nunito',sans-serif !important; font-weight:800 !important;
    font-size:1rem !important; padding:10px 24px !important;
    box-shadow:0 4px 20px rgba(200,0,255,0.4) !important; transition:all 0.3s ease !important;
}
.stButton>button:hover { transform:translateY(-3px) scale(1.03) !important; box-shadow:0 8px 30px rgba(200,0,255,0.7) !important; }
.stButton>button:active{transform:scale(0.96) !important;}

.stTextInput>div>div>input,.stNumberInput>div>div>input,
.stSelectbox>div>div,.stTextArea>div>div>textarea,
input[type="text"], input[type="number"], textarea {
    background:rgba(255,255,255,0.06) !important;
    border:1px solid rgba(255,255,255,0.15) !important;
    border-radius:12px !important; color:#fff !important;
    caret-color:#fff !important;
}
input[type="text"]::placeholder, textarea::placeholder { color:rgba(255,255,255,0.4) !important; }

/* Chat input fix */
.stChatInput textarea, .stChatInputContainer textarea {
    background:rgba(255,255,255,0.08) !important;
    color:#fff !important; border-radius:50px !important;
    border:1px solid rgba(200,0,255,0.4) !important;
}

/* Scrollable chat container */
.chat-scroll-container {
    max-height:450px; overflow-y:auto;
    padding:10px; border-radius:16px;
    background:rgba(255,255,255,0.02);
    border:1px solid rgba(255,255,255,0.08);
    display:flex; flex-direction:column;
}
.chat-scroll-container::-webkit-scrollbar{width:4px;}
.chat-scroll-container::-webkit-scrollbar-thumb{background:rgba(200,0,255,0.4);border-radius:4px;}

/* Spin animation */
@keyframes wheelSpin {
    0%{transform:rotate(0deg)}
    100%{transform:rotate(1440deg)}
}
.spinning { animation:wheelSpin 1.5s cubic-bezier(0.17,0.67,0.12,1) forwards; }

.stTabs [data-baseweb="tab-list"] { background:rgba(255,255,255,0.04); border-radius:50px; padding:4px; gap:4px; }
.stTabs [data-baseweb="tab"] { border-radius:50px !important; color:rgba(255,255,255,0.6) !important; font-weight:800 !important; }
.stTabs [aria-selected="true"] { background:linear-gradient(135deg,#6e00ff,#c800ff) !important; color:#fff !important; box-shadow:0 0 15px rgba(200,0,255,0.4) !important; }

#MainMenu,footer,header{visibility:hidden;}
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# GAME CONSTANTS
# ─────────────────────────────────────────────
RANK_SYSTEM = [
    (0,    "🥉 Bronze Rookie",    "linear-gradient(135deg,#cd7f32,#8b4513)"),
    (500,  "🥈 Silver Fighter",   "linear-gradient(135deg,#c0c0c0,#808080)"),
    (1500, "🥇 Gold Warrior",     "linear-gradient(135deg,#ffd700,#ff8c00)"),
    (3000, "💎 Diamond Champion", "linear-gradient(135deg,#00bfff,#0080ff)"),
    (6000, "🔮 Platinum Legend",  "linear-gradient(135deg,#da70d6,#8b008b)"),
    (10000,"👑 Mythic God",       "linear-gradient(135deg,#ff006e,#c800ff,#6e00ff)"),
]

BOSSES = [
    {"name":"Couch Potato 🛋️",         "hp":100,  "emoji":"🛋️", "reward_xp":200,  "level_req":1,  "desc":"The laziest enemy. Complete 3 workouts to defeat it!"},
    {"name":"Junk Food Dragon 🍕",      "hp":250,  "emoji":"🍕", "reward_xp":400,  "level_req":3,  "desc":"Breathes pizza fire! Eat healthy for 5 days to win."},
    {"name":"Procrastination Demon 😈", "hp":400,  "emoji":"😈", "reward_xp":600,  "level_req":5,  "desc":"Makes you skip! Get a 7-day streak to destroy it."},
    {"name":"Fatigue Giant 😴",         "hp":600,  "emoji":"😴", "reward_xp":900,  "level_req":8,  "desc":"Drains energy! Sleep 7+ hours for 7 days."},
    {"name":"Sugar Overlord 🍬",        "hp":900,  "emoji":"🍬", "reward_xp":1400, "level_req":12, "desc":"The sweet temptation. Complete 20 workouts!"},
    {"name":"Dark Sloth Lord 🦥",       "hp":1500, "emoji":"🦥", "reward_xp":2500, "level_req":20, "desc":"Final boss! Reach a 30-day streak!"},
]

POWERUPS = [
    {"name":"⚡ XP Boost",       "cost":100, "desc":"Double XP for next check-in!",    "effect":"xp_boost",   "emoji":"⚡"},
    {"name":"🛡️ Streak Shield",  "cost":150, "desc":"Protect streak from 1 miss!",      "effect":"shield",     "emoji":"🛡️"},
    {"name":"💊 Energy Drink",   "cost":80,  "desc":"+50 instant XP!",                  "effect":"instant_xp", "emoji":"💊"},
    {"name":"🎯 Mission Master", "cost":200, "desc":"All missions give 2x XP today!",   "effect":"mission_2x", "emoji":"🎯"},
    {"name":"🔮 Boss Damage+",   "cost":120, "desc":"Deal double boss damage today!",   "effect":"boss_dmg",   "emoji":"🔮"},
    {"name":"🌟 Lucky Charm",    "cost":90,  "desc":"Get an extra Spin Wheel spin!",    "effect":"extra_spin", "emoji":"🌟"},
]

SPIN_WHEEL_PRIZES = [
    {"label":"💎 +200 XP",         "xp":200, "coins":0,   "emoji":"💎", "weight":5},
    {"label":"⚡ +100 XP",         "xp":100, "coins":0,   "emoji":"⚡", "weight":15},
    {"label":"🪙 +50 Coins",       "xp":0,   "coins":50,  "emoji":"🪙", "weight":20},
    {"label":"🎯 +75 XP",          "xp":75,  "coins":0,   "emoji":"🎯", "weight":18},
    {"label":"💊 Free Power-Up",   "xp":0,   "coins":0,   "emoji":"💊", "weight":8, "special":"free_powerup"},
    {"label":"🔥 +150 XP",         "xp":150, "coins":0,   "emoji":"🔥", "weight":10},
    {"label":"🪙 +25 Coins",       "xp":0,   "coins":25,  "emoji":"🪙", "weight":25},
    {"label":"👑 JACKPOT +300 XP", "xp":300, "coins":100, "emoji":"👑", "weight":2},
    {"label":"🎪 Try Again +10",   "xp":10,  "coins":0,   "emoji":"🎪", "weight":12},
    {"label":"💰 +75 Coins",       "xp":0,   "coins":75,  "emoji":"💰", "weight":10},
]

FAKE_LEADERBOARD = [
    {"name":"🦁 ArjunFit",    "xp":8420, "streak":45, "level":17},
    {"name":"⚡ PriyaStrong", "xp":7150, "streak":38, "level":15},
    {"name":"🔥 RahulBeast",  "xp":6300, "streak":29, "level":13},
    {"name":"💎 NehaQueen",   "xp":5800, "streak":22, "level":12},
    {"name":"🚀 VikramPro",   "xp":4900, "streak":18, "level":10},
    {"name":"⭐ SunilXP",     "xp":3700, "streak":14, "level":8},
    {"name":"🌟 AnkitaRun",   "xp":2600, "streak":9,  "level":6},
    {"name":"🎯 KaranFlex",   "xp":1800, "streak":6,  "level":4},
]

AVATAR_SHOP = [
    {"emoji":"🦸","name":"Hero",       "cost":0,    "unlocked_at":1},
    {"emoji":"🧙","name":"Wizard",     "cost":200,  "unlocked_at":3},
    {"emoji":"🦊","name":"Fox",        "cost":350,  "unlocked_at":5},
    {"emoji":"🐉","name":"Dragon",     "cost":500,  "unlocked_at":8},
    {"emoji":"🦁","name":"Lion King",  "cost":700,  "unlocked_at":10},
    {"emoji":"🤖","name":"Cyborg",     "cost":1000, "unlocked_at":15},
    {"emoji":"🚀","name":"Rocket",     "cost":1500, "unlocked_at":20},
    {"emoji":"👑","name":"Royalty",    "cost":2500, "unlocked_at":30},
    {"emoji":"🔮","name":"Mystic",     "cost":3000, "unlocked_at":40},
    {"emoji":"⚡","name":"Thunder God","cost":5000, "unlocked_at":50},
]


def get_rank(xp: int):
    rn, rg = RANK_SYSTEM[0][1], RANK_SYSTEM[0][2]
    for threshold, name, grad in RANK_SYSTEM:
        if xp >= threshold:
            rn, rg = name, grad
    return rn, rg


def get_current_boss(data: dict):
    level = data["user"].get("level", 1)
    defeated = data.get("defeated_bosses", [])
    for boss in BOSSES:
        if boss["name"] not in defeated and level >= boss["level_req"]:
            return boss
    return None


def deal_boss_damage(data: dict, dmg: int) -> dict:
    boss = get_current_boss(data)
    if not boss:
        return data
    key = f"boss_hp_{boss['name']}"
    if key not in data:
        data[key] = boss["hp"]
    data[key] = max(0, data[key] - dmg)
    if data[key] == 0:
        data.setdefault("defeated_bosses", []).append(boss["name"])
        data, _ = add_xp(data, boss["reward_xp"])
        st.session_state.boss_defeated = boss
    return data


# ─────────────────────────────────────────────
# SESSION STATE INIT
# ─────────────────────────────────────────────
defaults = {
    "data": None, "chat_history": [], "page": "home",
    "show_celebration": False, "celebration_msg": "",
    "missions_done": set(), "daily_missions": None,
    "workout_plan": None, "spin_result": None,
    "spin_count": 0, "boss_defeated": None,
    "active_powerups": set(), "last_spin_date": "",
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

if st.session_state.data is None:
    st.session_state.data = load_data()
if st.session_state.daily_missions is None:
    st.session_state.daily_missions = get_daily_missions()
if st.session_state.last_spin_date != str(date.today()):
    st.session_state.spin_count = 0
    st.session_state.last_spin_date = str(date.today())
# First-time user → send to settings
if not st.session_state.data["user"].get("name") and st.session_state.page == "home":
    st.session_state.page = "onboard"


def show_celebration(msg: str):
    st.session_state.show_celebration = True
    st.session_state.celebration_msg = msg


# ─────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────
with st.sidebar:
    data = st.session_state.data
    user = data["user"]
    streak = calculate_streak(data)
    data["streak"] = streak
    xp = user.get("xp", 0)
    rank_name, rank_grad = get_rank(xp)
    level = user.get("level", 1)
    xp_progress = min((xp % 500) / 500 * 100, 100)

    st.markdown(f"""
    <div style="text-align:center;padding:20px 10px 10px;">
        <div class="mascot">{user.get('avatar','🦸')}</div>
        <div style="color:#fff;font-family:'Fredoka One',cursive;font-size:1.7rem;margin-top:6px;">
            {user.get('name','Champion') or 'Champion'}
        </div>
        <span class="level-badge">⭐ LEVEL {level}</span>
        <br><br>
        <span class="rank-badge" style="background:{rank_grad};color:#fff;">{rank_name}</span>
    </div>
    <div style="padding:0 8px;">
        <div style="display:flex;justify-content:space-between;color:rgba(255,255,255,0.7);font-size:.8rem;margin-bottom:3px;">
            <span>⚡ {xp} XP</span><span>Next: {level*500} XP</span>
        </div>
        <div class="xp-bar-container">
            <div class="xp-bar-fill" style="width:{xp_progress}%"></div>
        </div>
        <div style="display:flex;justify-content:space-between;color:rgba(255,255,255,0.65);font-size:.82rem;margin-top:5px;">
            <span>🪙 {user.get('coins',0)}</span>
            <span>🔥 {streak}d</span>
            <span>💀 {len(data.get('defeated_bosses',[]))} bosses</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    if st.session_state.active_powerups:
        st.markdown(f"""
        <div style="background:rgba(0,200,255,0.1);border:1px solid rgba(0,200,255,0.3);
                    border-radius:10px;padding:8px;text-align:center;margin:8px 0;">
            <span style="color:#00c8ff;font-size:.78rem;font-weight:700;">⚡ ACTIVE BUFFS</span><br>
            {'  '.join(st.session_state.active_powerups)}
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")
    nav_items = [
        ("🏠","Home","home"),("✅","Daily Check-In","checkin"),
        ("⚔️","Boss Battle","boss"),("🏋️","Workout Quest","workout"),
        ("🎰","Spin Wheel","spin"),("🛒","Power-Up Shop","shop"),
        ("🤖","FitBuddy AI","chat"),("📊","Progress","progress"),
        ("🎯","Missions","missions"),("🏆","Badges","badges"),
        ("🌍","Leaderboard","leaderboard"),("⚙️","Settings","settings"),
    ]
    for icon, label, page_key in nav_items:
        if st.button(f"{icon} {label}", key=f"nav_{page_key}", use_container_width=True):
            st.session_state.page = page_key
            st.rerun()


# ─────────────────────────────────────────────
# CELEBRATION OVERLAY
# ─────────────────────────────────────────────
if st.session_state.show_celebration:
    st.markdown(f"""
    <div class="celebration">
        <div style="font-size:4rem">🎉🎊🎉</div>
        <div style="font-family:'Fredoka One',cursive;font-size:2.2rem;color:#ffd200;margin:10px 0;">
            {st.session_state.celebration_msg}
        </div>
        <div style="color:rgba(255,255,255,0.85);">Keep crushing it, Champion! ⚡</div>
    </div>
    """, unsafe_allow_html=True)
    if st.button("🚀 AWESOME! Let's Go!", key="close_celeb"):
        st.session_state.show_celebration = False
        st.rerun()
    st.stop()

if st.session_state.boss_defeated:
    boss = st.session_state.boss_defeated
    st.markdown(f"""
    <div style="background:linear-gradient(135deg,rgba(255,150,0,0.95),rgba(255,0,100,0.95));
                border-radius:24px;padding:30px;text-align:center;margin-bottom:20px;
                box-shadow:0 0 80px rgba(255,100,0,0.7);">
        <div style="font-size:5rem">{boss['emoji']}</div>
        <div style="font-family:'Fredoka One',cursive;font-size:2.5rem;color:#fff;">BOSS DEFEATED! 💥</div>
        <div style="color:rgba(255,255,255,0.9);font-size:1.2rem;margin:10px 0;">You destroyed {boss['name']}!</div>
        <div style="font-family:'Fredoka One',cursive;color:#ffd200;font-size:1.8rem;">+{boss['reward_xp']} XP! 🏆</div>
    </div>
    """, unsafe_allow_html=True)
    if st.button("💪 CLAIM VICTORY!", key="claim_boss"):
        st.session_state.boss_defeated = None
        save_data(st.session_state.data)
        st.rerun()
    st.stop()


# ═══════════════════════════════════════════════
# PAGE: ONBOARDING (first time)
# ═══════════════════════════════════════════════
if st.session_state.page == "onboard":
    st.markdown("""
    <div class="hero-banner">
        <h1 class="hero-title">⚔️ Welcome to FitBuddy RPG!</h1>
        <p class="hero-sub">Set up your hero profile to begin your fitness adventure! 🚀</p>
    </div>
    """, unsafe_allow_html=True)
    data = st.session_state.data
    st.markdown("<p style='color:rgba(255,255,255,0.8);font-size:1.1rem;text-align:center;'>Tell us about yourself to get personalised AI workouts, boss battles & more!</p>", unsafe_allow_html=True)
    col1, col2 = st.columns(2)
    with col1:
        name   = st.text_input("🦸 Your Hero Name", placeholder="e.g. Arjun, Priya...")
        age    = st.number_input("🎂 Age", 10, 100, 22)
        weight = st.number_input("⚖️ Weight (kg)", 30, 250, 65)
        height = st.number_input("📏 Height (cm)", 100, 250, 170)
    with col2:
        goals = ["Lose Weight","Build Muscle","Stay Fit","Improve Endurance","Get Flexible","Build Strength","General Wellness"]
        goal = st.selectbox("🎯 Fitness Goal", goals)
        avatar = st.selectbox("🎭 Choose Starting Avatar", ["🦸 Hero","🧙 Wizard","🦊 Fox","🦁 Lion","🤖 Cyborg"])
        st.markdown('<div style="background:rgba(110,0,255,0.2);border:1px solid rgba(200,0,255,0.3);border-radius:14px;padding:16px;margin-top:10px;"><div style="color:#c800ff;font-weight:800;">🎮 What you get:</div><div style="color:rgba(255,255,255,0.8);font-size:.9rem;margin-top:6px;">⚔️ Boss Battles • 🎰 Spin Wheel<br>🤖 AI Coach • 🏆 Badges • 🌍 Leaderboard<br>⚡ XP System • 🛒 Power-Up Shop</div></div>', unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("🚀 START MY FITNESS ADVENTURE!", use_container_width=True):
        if name.strip():
            data["user"].update({"name":name.strip(),"age":age,"weight":weight,"height":height,"goal":goal,"avatar":avatar.split()[0]})
            save_data(data); st.session_state.data = data
            st.session_state.page = "home"
            show_celebration(f"Welcome {name}! Your adventure begins NOW! ⚔️🔥")
            st.rerun()
        else:
            st.error("Please enter your hero name to continue! 🦸")

# ═══════════════════════════════════════════════
# PAGE: HOME
# ═══════════════════════════════════════════════
elif st.session_state.page == "home":
    data = st.session_state.data
    user = data["user"]
    streak = data.get("streak", 0)
    xp = user.get("xp", 0)

    st.markdown("""
    <div class="hero-banner">
        <h1 class="hero-title">⚔️ FitBuddy RPG</h1>
        <p class="hero-sub">Your Fitness Adventure! Level up, slay bosses, become a legend! 🏆</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(f'<div class="quote-box">💬 "{get_random_quote()}"</div>', unsafe_allow_html=True)

    c1,c2,c3,c4,c5 = st.columns(5)
    for col,icon,val,label in [
        (c1,"🔥",streak,"Day Streak"),(c2,"⚡",xp,"Total XP"),
        (c3,"🏆",len(data.get("badges",[])),"Badges"),
        (c4,"💀",len(data.get("defeated_bosses",[])),"Bosses Slain"),
        (c5,"🪙",user.get("coins",0),"Coins"),
    ]:
        with col:
            vhtml = f'<div class="streak-display">{val}</div>' if icon=="🔥" else f'<div class="stat-value">{val}</div>'
            st.markdown(f'<div class="stat-card"><span class="stat-icon">{icon}</span>{vhtml}<div class="stat-label">{label}</div></div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    col_boss, col_chart = st.columns([1,2])

    with col_boss:
        boss = get_current_boss(data)
        if boss:
            hp_key = f"boss_hp_{boss['name']}"
            cur_hp = data.get(hp_key, boss["hp"])
            hp_pct = (cur_hp / boss["hp"]) * 100
            st.markdown(f"""
            <div class="boss-card">
                <div style="font-size:3.5rem">{boss['emoji']}</div>
                <div style="font-family:'Fredoka One',cursive;color:#ff4500;font-size:1.3rem;">{boss['name']}</div>
                <div style="color:rgba(255,255,255,0.65);font-size:.82rem;margin:6px 0;">{boss['desc'][:55]}...</div>
                <div style="color:#ff6600;font-size:.82rem;">❤️ {cur_hp}/{boss['hp']} HP</div>
                <div class="boss-bar-container"><div class="boss-bar-fill" style="width:{hp_pct}%"></div></div>
            </div>
            """, unsafe_allow_html=True)
            if st.button("⚔️ Go to Battle!", use_container_width=True, key="home_boss_btn"):
                st.session_state.page = "boss"; st.rerun()
        else:
            st.markdown('<div class="boss-card"><div style="font-size:3rem">👑</div><div style="font-family:Fredoka One,cursive;color:#ffd200;font-size:1.3rem;">ALL BOSSES DEFEATED!</div><div style="color:rgba(255,255,255,0.7);margin-top:8px;">You are a LEGEND 🏆</div></div>', unsafe_allow_html=True)

    with col_chart:
        st.markdown("<h3 style='color:#fff;font-family:Fredoka One,cursive;'>📅 This Week</h3>", unsafe_allow_html=True)
        weekly_df = get_weekly_data(data)
        colors = ["#c800ff" if v else "rgba(255,255,255,0.07)" for v in weekly_df["active"]]
        fig = go.Figure(data=[go.Bar(
            x=weekly_df["date"],y=[1]*7,marker_color=colors,
            text=["✅" if v else "❌" for v in weekly_df["active"]],
            textposition="outside",textfont=dict(size=18),
        )])
        fig.update_layout(
            plot_bgcolor="rgba(0,0,0,0)",paper_bgcolor="rgba(0,0,0,0)",
            font=dict(color="rgba(255,255,255,0.7)"),
            yaxis=dict(showticklabels=False,showgrid=False,zeroline=False),
            xaxis=dict(showgrid=False),showlegend=False,
            margin=dict(l=10,r=10,t=30,b=10),height=200,
        )
        st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})

    st.markdown("<br>", unsafe_allow_html=True)
    q1,q2,q3,q4 = st.columns(4)
    for col, lbl, pg in [(q1,"✅ Check-In +XP","checkin"),(q2,"🎰 Spin Wheel!","spin"),(q3,"🤖 Ask FitBuddy","chat"),(q4,"⚔️ Boss Battle","boss")]:
        with col:
            if st.button(lbl, use_container_width=True, key=f"home_{pg}"):
                st.session_state.page=pg; st.rerun()


# ═══════════════════════════════════════════════
# PAGE: BOSS BATTLE
# ═══════════════════════════════════════════════
elif st.session_state.page == "boss":
    st.markdown("<h1 style='color:#ff4500;font-family:Fredoka One,cursive;text-shadow:0 0 20px #ff4500;'>⚔️ Boss Battle Arena</h1>", unsafe_allow_html=True)
    data = st.session_state.data
    boss = get_current_boss(data)

    if not boss:
        st.markdown('<div style="text-align:center;padding:60px;"><div style="font-size:5rem">👑</div><div style="font-family:Fredoka One,cursive;font-size:3rem;color:#ffd200;">ALL BOSSES SLAIN!</div><div style="color:rgba(255,255,255,0.8);font-size:1.2rem;margin-top:12px;">You are the ultimate Fitness Legend! 🏆</div></div>', unsafe_allow_html=True)
    else:
        hp_key = f"boss_hp_{boss['name']}"
        if hp_key not in data: data[hp_key] = boss["hp"]
        cur_hp = data[hp_key]
        hp_pct = (cur_hp / boss["hp"]) * 100
        base_dmg = max(5, data["user"].get("level",1) * 8)

        col_arena, col_moves = st.columns([2,1])
        with col_arena:
            st.markdown(f"""
            <div class="boss-card" style="margin-bottom:20px;">
                <div style="font-size:5rem;filter:drop-shadow(0 0 30px rgba(255,0,0,0.8));">{boss['emoji']}</div>
                <div style="font-family:'Fredoka One',cursive;font-size:2.5rem;color:#ff4500;text-shadow:0 0 20px #ff4500;">{boss['name']}</div>
                <div style="color:rgba(255,255,255,0.75);margin:8px 0;">{boss['desc']}</div>
                <div style="font-family:'Fredoka One',cursive;color:#ff6600;font-size:1.2rem;">❤️ {cur_hp} / {boss['hp']} HP</div>
                <div class="boss-bar-container" style="margin-top:10px;"><div class="boss-bar-fill" style="width:{hp_pct}%"></div></div>
                <div style="color:rgba(255,255,255,0.5);font-size:.8rem;margin-top:6px;">🎁 Defeat reward: +{boss['reward_xp']} XP</div>
            </div>
            <div style="text-align:center;font-family:'Fredoka One',cursive;font-size:1.5rem;color:#ffd200;margin:10px 0;">
                {data['user'].get('avatar','🦸')} YOU &nbsp; ⚔️ VS ⚔️ &nbsp; {boss['emoji']} BOSS
            </div>
            """, unsafe_allow_html=True)

        with col_moves:
            st.markdown("<h3 style='color:#fff;font-family:Fredoka One,cursive;'>💥 Choose Attack</h3>", unsafe_allow_html=True)
            attacks = [
                ("👊 Quick Strike",  base_dmg,   0),
                ("⚡ Power Blast",   base_dmg*2,  20),
                ("🔥 Combo Crusher", base_dmg*3,  40),
                ("💥 Ultimate Move", base_dmg*6,  100),
            ]
            coins = data["user"].get("coins", 0)
            for name, dmg, cost in attacks:
                boost = 2 if "🔮" in st.session_state.active_powerups else 1
                final_dmg = dmg * boost
                can = coins >= cost
                c1, c2 = st.columns([3,1])
                with c1:
                    st.markdown(f"""
                    <div style="background:rgba(255,255,255,0.06);border-radius:12px;padding:10px 14px;margin:4px 0;
                                border:1px solid rgba(255,{'200' if can else '50'},100,0.3);">
                        <div style="color:#fff;font-weight:800;">{name}</div>
                        <div style="color:{'#ff6600' if can else 'rgba(255,255,255,0.3)'};font-size:.8rem;">
                            💥{final_dmg} dmg {'| FREE' if cost==0 else f'| 🪙{cost}'}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                with c2:
                    if st.button("⚔️" if can else "🔒", key=f"atk_{name}", disabled=not can):
                        data["user"]["coins"] = coins - cost
                        data = deal_boss_damage(data, final_dmg)
                        data, lu = add_xp(data, final_dmg//2)
                        data, nb = check_and_award_badges(data)
                        save_data(data); st.session_state.data = data
                        msg = f"💥 {final_dmg} dmg! +{final_dmg//2} XP!"
                        if lu: msg += f" 🆙 LEVEL {data['user']['level']}!"
                        show_celebration(msg); st.rerun()

            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown(f"""
            <div style="background:rgba(255,165,0,0.1);border:1px solid rgba(255,165,0,0.3);border-radius:14px;padding:14px;">
                <div style="color:#ffd200;font-weight:800;margin-bottom:4px;">📋 Boss Challenge</div>
                <div style="color:rgba(255,255,255,0.75);font-size:.85rem;">{boss['desc']}</div>
            </div>
            """, unsafe_allow_html=True)
            if st.button("✅ Complete Challenge! MEGA DMG", use_container_width=True, key="boss_chal"):
                big = base_dmg * 10
                data = deal_boss_damage(data, big)
                data, lu = add_xp(data, big)
                data, nb = check_and_award_badges(data)
                save_data(data); st.session_state.data = data
                show_celebration(f"🔥 CHALLENGE! {big} MEGA DAMAGE!"); st.rerun()

        st.markdown("<h3 style='color:#fff;font-family:Fredoka One,cursive;margin-top:30px;'>🗺️ Boss Roster</h3>", unsafe_allow_html=True)
        bcols = st.columns(3)
        defeated = data.get("defeated_bosses",[])
        for i, b in enumerate(BOSSES):
            is_def = b["name"] in defeated
            is_cur = b["name"] == boss["name"]
            is_lock = data["user"].get("level",1) < b["level_req"] and not is_def
            with bcols[i%3]:
                bc = "#00ff80" if is_def else ("#ff4500" if is_cur else "rgba(255,255,255,0.1)")
                bg = "rgba(0,255,128,0.1)" if is_def else ("rgba(255,69,0,0.15)" if is_cur else "rgba(255,255,255,0.04)")
                status = "✅ DEFEATED" if is_def else ("⚔️ CURRENT" if is_cur else ("🔒 LOCKED" if is_lock else "⏳ WAITING"))
                sc = "#00ff80" if is_def else ("#ff4500" if is_cur else "rgba(255,255,255,0.4)")
                st.markdown(f'<div style="background:{bg};border:1px solid {bc};border-radius:14px;padding:14px;text-align:center;margin:4px 0;"><div style="font-size:2rem">{b["emoji"]}</div><div style="color:#fff;font-weight:800;font-size:.9rem;">{b["name"]}</div><div style="color:rgba(255,255,255,0.5);font-size:.75rem;">Req Lv.{b["level_req"]}</div><div style="color:{sc};font-size:.8rem;font-weight:700;margin-top:4px;">{status}</div></div>', unsafe_allow_html=True)


# ═══════════════════════════════════════════════
# PAGE: SPIN WHEEL
# ═══════════════════════════════════════════════
elif st.session_state.page == "spin":
    st.markdown("<h1 style='color:#ffd200;font-family:Fredoka One,cursive;text-shadow:0 0 20px #ffd200;'>🎰 Lucky Spin Wheel</h1>", unsafe_allow_html=True)
    data = st.session_state.data
    max_spins = 3 + (1 if "🌟" in st.session_state.active_powerups else 0)
    left = max(0, max_spins - st.session_state.spin_count)

    st.markdown(f'<div class="quote-box" style="border-color:#ffd200;">🎰 Spin for XP, Coins & Power-Ups! <strong>{left}/{max_spins} spins left today</strong></div>', unsafe_allow_html=True)

    fig_w = go.Figure(data=[go.Pie(
        labels=[p["label"] for p in SPIN_WHEEL_PRIZES],
        values=[p["weight"] for p in SPIN_WHEEL_PRIZES],
        hole=0.45,
        marker=dict(
            colors=["#6e00ff","#c800ff","#ff006e","#ff6b00","#ffd200","#00c8ff","#00ff80","#ff4500","#8b00ff","#ff1493"],
            line=dict(color='#000',width=2)
        ),
        textinfo="label", textfont=dict(size=11,color='white',family='Fredoka One'),
        hovertemplate="<b>%{label}</b><extra></extra>",
    )])
    fig_w.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        showlegend=False, margin=dict(l=20,r=20,t=20,b=20), height=380,
        annotations=[dict(text=f"🎰<br>{left}<br>left",x=0.5,y=0.5,
                         font=dict(size=22,color='white',family='Fredoka One'),showarrow=False)]
    )
    st.plotly_chart(fig_w, use_container_width=True, config={'displayModeBar': False})

    col_spin, col_res = st.columns(2)
    with col_spin:
        if left > 0:
            if st.button("🎰 SPIN IT! 🎰", use_container_width=True, key="spin_btn"):
                weights = [p["weight"] for p in SPIN_WHEEL_PRIZES]
                r = random.uniform(0, sum(weights))
                cum = 0
                chosen = SPIN_WHEEL_PRIZES[-1]
                for prize in SPIN_WHEEL_PRIZES:
                    cum += prize["weight"]
                    if r <= cum: chosen = prize; break
                st.session_state.spin_result = chosen
                st.session_state.spin_count += 1
                if chosen.get("xp",0): data, _ = add_xp(data, chosen["xp"])
                if chosen.get("coins",0): data["user"]["coins"] = data["user"].get("coins",0) + chosen["coins"]
                if chosen.get("special") == "free_powerup":
                    rpu = random.choice(POWERUPS)
                    st.session_state.active_powerups.add(rpu["emoji"])
                data, nb = check_and_award_badges(data)
                save_data(data); st.session_state.data = data
                st.rerun()
        else:
            st.markdown('<div style="text-align:center;padding:24px;background:rgba(255,255,255,0.05);border-radius:16px;"><div style="font-size:2rem">⏰</div><div style="color:rgba(255,255,255,0.6);">No spins left today!</div><div style="color:rgba(255,255,255,0.35);font-size:.85rem;">Come back tomorrow!</div></div>', unsafe_allow_html=True)

    with col_res:
        if st.session_state.spin_result:
            p = st.session_state.spin_result
            lines = []
            if p.get("xp"): lines.append(f"⚡ +{p['xp']} XP Added!")
            if p.get("coins"): lines.append(f"🪙 +{p['coins']} Coins!")
            if p.get("special")=="free_powerup": lines.append("💊 Free Power-Up!")
            st.markdown(f"""
            <div class="spin-result">
                <div style="font-size:3rem">{p['emoji']}</div>
                <div style="color:#ffd200;">{p['label']}</div>
                <div style="font-size:1rem;color:rgba(255,255,255,0.9);margin-top:8px;font-family:Nunito,sans-serif;">
                    {'<br>'.join(lines) if lines else '🎪 Better luck next spin!'}
                </div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown(f'<div style="text-align:center;margin-top:16px;color:rgba(255,255,255,0.45);">Spins: {"".join(["🟣" if i<st.session_state.spin_count else "⚪" for i in range(max_spins)])}</div>', unsafe_allow_html=True)


# ═══════════════════════════════════════════════
# PAGE: POWER-UP SHOP
# ═══════════════════════════════════════════════
elif st.session_state.page == "shop":
    st.markdown("<h1 style='color:#00c8ff;font-family:Fredoka One,cursive;text-shadow:0 0 20px #00c8ff;'>🛒 Power-Up Shop</h1>", unsafe_allow_html=True)
    data = st.session_state.data
    coins = data["user"].get("coins",0)

    st.markdown(f'<div class="quote-box" style="border-color:#00c8ff;">🪙 Your Coins: <strong style="color:#ffd200;font-size:1.3rem;">{coins}</strong> — Earn by check-ins, missions & spins!</div>', unsafe_allow_html=True)

    st.markdown("<h3 style='color:#fff;font-family:Fredoka One,cursive;'>⚡ Power-Ups</h3>", unsafe_allow_html=True)
    pu_cols = st.columns(3)
    for i, pu in enumerate(POWERUPS):
        can = coins >= pu["cost"]
        active = pu["emoji"] in st.session_state.active_powerups
        with pu_cols[i%3]:
            sc = "#00ff80" if active else ("#ffd200" if can else "rgba(255,255,255,0.3)")
            st.markdown(f"""
            <div class="powerup-card" style="{'opacity:0.55' if not can and not active else ''}">
                <div style="font-size:2.5rem">{pu['emoji']}</div>
                <div style="color:#fff;font-family:'Fredoka One',cursive;font-size:1.1rem;margin:6px 0;">{pu['name']}</div>
                <div style="color:rgba(255,255,255,0.7);font-size:.85rem;">{pu['desc']}</div>
                <div style="color:{sc};font-weight:800;margin-top:8px;">{'✅ ACTIVE' if active else f'🪙 {pu["cost"]} coins'}</div>
            </div>
            """, unsafe_allow_html=True)
            if not active:
                if st.button(f"Buy {pu['emoji']}", key=f"buy_{pu['effect']}", disabled=not can, use_container_width=True):
                    data["user"]["coins"] = coins - pu["cost"]
                    # Apply instant XP power-up immediately
                    if pu["effect"] == "instant_xp":
                        data, lu = add_xp(data, 50)
                    else:
                        st.session_state.active_powerups.add(pu["emoji"])
                    save_data(data); st.session_state.data = data
                    show_celebration(f"{pu['emoji']} {pu['name']} Activated! 🚀"); st.rerun()

    st.markdown("<br><h3 style='color:#fff;font-family:Fredoka One,cursive;'>🎭 Avatar Shop</h3>", unsafe_allow_html=True)
    av_cols = st.columns(5)
    cur_av = data["user"].get("avatar","🦸")
    usr_lv = data["user"].get("level",1)
    for i, av in enumerate(AVATAR_SHOP):
        can_buy = usr_lv >= av["unlocked_at"] and coins >= av["cost"]
        selected = cur_av == av["emoji"]
        locked = usr_lv < av["unlocked_at"]
        with av_cols[i%5]:
            border = "2px solid #c800ff" if selected else "1px solid rgba(255,255,255,0.1)"
            bg = "rgba(200,0,255,0.2)" if selected else ("rgba(255,255,255,0.03)" if locked else "rgba(255,255,255,0.06)")
            st.markdown(f"""
            <div style="background:{bg};border:{border};border-radius:14px;padding:14px;text-align:center;opacity:{'0.4' if locked else '1'};">
                <div style="font-size:2.2rem">{'🔒' if locked else av['emoji']}</div>
                <div style="color:#fff;font-size:.85rem;font-weight:700;">{av['name']}</div>
                <div style="color:rgba(255,255,255,0.45);font-size:.72rem;">Lv.{av['unlocked_at']}</div>
                <div style="color:#ffd200;font-size:.78rem;">{'FREE' if av['cost']==0 else f'🪙{av["cost"]}'}</div>
                {'<div style="color:#c800ff;font-size:.75rem;">● EQUIPPED</div>' if selected else ''}
            </div>
            """, unsafe_allow_html=True)
            if not selected and not locked:
                lbl = "Equip" if av["cost"]==0 else f"Buy 🪙{av['cost']}"
                if st.button(lbl, key=f"av_{av['emoji']}", disabled=not can_buy and av["cost"]>0, use_container_width=True):
                    if av["cost"]>0: data["user"]["coins"] = coins - av["cost"]
                    data["user"]["avatar"] = av["emoji"]
                    save_data(data); st.session_state.data = data
                    show_celebration(f"{av['emoji']} avatar equipped! 🎭"); st.rerun()


# ═══════════════════════════════════════════════
# PAGE: LEADERBOARD
# ═══════════════════════════════════════════════
elif st.session_state.page == "leaderboard":
    st.markdown("<h1 style='color:#ffd200;font-family:Fredoka One,cursive;text-shadow:0 0 20px #ffd200;'>🌍 Global Leaderboard</h1>", unsafe_allow_html=True)
    data = st.session_state.data
    user = data["user"]
    my_xp = user.get("xp",0)

    full_lb = FAKE_LEADERBOARD.copy()
    full_lb.append({"name":f"{user.get('avatar','🦸')} {user.get('name','You') or 'You'} ← YOU","xp":my_xp,"streak":data.get("streak",0),"level":user.get("level",1)})
    full_lb.sort(key=lambda x: x["xp"], reverse=True)
    my_rank = next(i+1 for i,e in enumerate(full_lb) if "← YOU" in e["name"])

    st.markdown(f"""
    <div style="background:linear-gradient(135deg,rgba(200,0,255,0.2),rgba(110,0,255,0.15));
                border:1px solid rgba(200,0,255,0.4);border-radius:20px;
                padding:20px;text-align:center;margin-bottom:20px;">
        <div style="font-family:'Fredoka One',cursive;font-size:1rem;color:rgba(255,255,255,0.65);">YOUR GLOBAL RANK</div>
        <div style="font-family:'Fredoka One',cursive;font-size:4rem;color:#ffd200;text-shadow:0 0 30px #ffd200;">#{my_rank}</div>
        <div style="color:rgba(255,255,255,0.75);">out of {len(full_lb)} fighters worldwide</div>
    </div>
    """, unsafe_allow_html=True)

    medals = ["🥇","🥈","🥉"]
    for i, entry in enumerate(full_lb[:10]):
        is_me = "← YOU" in entry["name"]
        medal = medals[i] if i<3 else f"#{i+1}"
        rn, rg = get_rank(entry["xp"])
        st.markdown(f"""
        <div class="leaderboard-row {'you' if is_me else ''}">
            <div style="display:flex;align-items:center;gap:12px;">
                <span style="font-size:1.5rem;min-width:40px;text-align:center;">{medal}</span>
                <div>
                    <div style="color:#fff;font-weight:800;">{entry['name']}</div>
                    <span class="rank-badge" style="background:{rg};color:#fff;font-size:.72rem;padding:2px 10px;">{rn}</span>
                </div>
            </div>
            <div style="text-align:right;">
                <div style="color:#ffd200;font-family:'Fredoka One',cursive;font-size:1.1rem;">⚡ {entry['xp']:,}</div>
                <div style="color:rgba(255,255,255,0.5);font-size:.78rem;">Lv.{entry['level']} • 🔥{entry['streak']}d</div>
            </div>
        </div>
        """, unsafe_allow_html=True)


# ═══════════════════════════════════════════════
# PAGE: DAILY CHECK-IN
# ═══════════════════════════════════════════════
elif st.session_state.page == "checkin":
    st.markdown("<h1 style='color:#fff;font-family:Fredoka One,cursive;'>✅ Daily Check-In</h1>", unsafe_allow_html=True)
    data = st.session_state.data
    today = str(date.today())
    already = today in data.get("checkins",{})

    if already:
        s = calculate_streak(data)
        st.markdown(f'<div style="background:linear-gradient(135deg,rgba(0,255,128,0.2),rgba(0,200,100,0.15));border:1px solid rgba(0,255,128,0.4);border-radius:24px;padding:40px;text-align:center;"><div style="font-size:5rem">🎉</div><div style="font-family:Fredoka One,cursive;font-size:2.5rem;color:#00ff80;">Already Checked In!</div><div style="color:rgba(255,255,255,0.8);margin:10px 0;">Streak: <span style="color:#ffd200;font-family:Fredoka One,cursive;font-size:1.5rem;">🔥 {s} Days</span></div><div style="color:rgba(255,255,255,0.55);">Come back tomorrow for more XP! ⚔️</div></div>', unsafe_allow_html=True)
    else:
        x2 = "⚡" in st.session_state.active_powerups
        if x2: st.markdown('<div class="quote-box" style="border-color:#ffd200;">⚡ XP BOOST ACTIVE — All XP doubled! 🚀</div>', unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        with col1:
            mood = st.slider("😊 Mood (1=Bad → 5=Amazing)",1,5,3)
            energy = st.slider("⚡ Energy (1=Dead → 5=BEAST)",1,5,3)
            workout_done = st.checkbox("🏋️ Crushed a workout today?")
            water = st.slider("💧 Glasses of water",0,12,6)
        with col2:
            sleep = st.slider("😴 Hours of sleep",0,12,7)
            steps = st.number_input("👟 Steps walked",min_value=0,value=0,step=500)
            healthy = st.checkbox("🥗 Ate healthy today?")
            notes = st.text_area("📝 Victory notes?",placeholder="What did you conquer today?")

        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("🚀 SUBMIT & CLAIM XP!", use_container_width=True):
            data["checkins"][today] = {"mood":mood,"energy":energy,"workout_done":workout_done,"water":water,"sleep":sleep,"steps":steps,"healthy_meal":healthy,"notes":notes,"timestamp":str(datetime.now())}
            if workout_done: data["workouts"].append({"date":today,"type":"checkin"})
            xp = 50 + (50 if workout_done else 0) + (25 if healthy else 0) + (20 if sleep>=7 else 0) + (15 if water>=8 else 0) + (20 if steps>=5000 else 0) + (10 if mood==5 else 0)
            if x2: xp *= 2
            if workout_done: data = deal_boss_damage(data,30)
            data, lu = add_xp(data,xp)
            data, nb = check_and_award_badges(data)
            data["streak"] = calculate_streak(data)
            save_data(data); st.session_state.data = data
            if x2: st.session_state.active_powerups.discard("⚡")
            msg = f"💪 +{xp} XP Claimed!"
            if lu: msg += f" 🆙 LEVEL {data['user']['level']}!"
            if nb: msg += f" 🏆 {nb[0]}!"
            show_celebration(msg); st.rerun()


# ═══════════════════════════════════════════════
# PAGE: WORKOUT
# ═══════════════════════════════════════════════
elif st.session_state.page == "workout":
    st.markdown("<h1 style='color:#fff;font-family:Fredoka One,cursive;'>🏋️ AI Workout Quest</h1>", unsafe_allow_html=True)
    data = st.session_state.data

    col1, col2 = st.columns([3,1])
    with col1:
        if st.button("⚡ Generate My Epic Quest!", use_container_width=True):
            with st.spinner("🤖 FitBuddy crafting your quest..."):
                plan = generate_workout_plan({**data["user"],"streak":data.get("streak",0)})
                st.session_state.workout_plan = plan
        if st.session_state.workout_plan:
            st.markdown(f'<div style="background:rgba(255,255,255,0.06);border:1px solid rgba(255,255,255,0.12);border-radius:20px;padding:24px;color:rgba(255,255,255,0.9);line-height:1.9;margin-top:16px;">{st.session_state.workout_plan.replace(chr(10),"<br>")}</div>', unsafe_allow_html=True)
            if st.button("✅ Quest Complete! +100 XP + Boss DMG", use_container_width=True):
                data["workouts"].append({"date":str(date.today()),"type":"quest"})
                data = deal_boss_damage(data,50)
                data, lu = add_xp(data,100)
                data, nb = check_and_award_badges(data)
                save_data(data); st.session_state.data = data
                show_celebration("Quest Done! +100 XP! Boss -50 HP! 💥"); st.rerun()
    with col2:
        st.markdown(f'<div class="stat-card"><span class="stat-icon">🏋️</span><div class="stat-value">{len(data.get("workouts",[]))}</div><div class="stat-label">Quests Done</div></div><br><div class="stat-card"><span class="stat-icon">🔥</span><div class="streak-display">{data.get("streak",0)}</div><div class="stat-label">Streak</div></div>', unsafe_allow_html=True)


# ═══════════════════════════════════════════════
# PAGE: CHAT
# ═══════════════════════════════════════════════
elif st.session_state.page == "chat":
    st.markdown("<h1 style='color:#fff;font-family:Fredoka One,cursive;'>🤖 FitBuddy AI Coach</h1>", unsafe_allow_html=True)
    data = st.session_state.data

    st.markdown('<div style="display:flex;align-items:center;gap:16px;background:linear-gradient(135deg,rgba(110,0,255,0.2),rgba(200,0,255,0.1));border-radius:20px;padding:16px 20px;margin-bottom:16px;border:1px solid rgba(200,0,255,0.3);"><div class="mascot" style="font-size:3rem;">🦸</div><div><div style="color:#fff;font-family:Fredoka One,cursive;font-size:1.4rem;">FitBuddy Online! ⚡</div><div style="color:rgba(255,255,255,0.6);font-size:.9rem;">Powered by Gemini 2.0 Flash 🤖</div></div></div>', unsafe_allow_html=True)

    qp_cols = st.columns(4)
    for i,(lbl,prompt) in enumerate([
        ("💪 Best exercises?","What are the best exercises for my fitness goal?"),
        ("🥗 Nutrition tips?","Give me nutrition tips for my goals"),
        ("😴 Recovery help?","How to recover between workouts?"),
        ("⚔️ Beat the boss?","How can I level up fast and beat my current boss?"),
    ]):
        with qp_cols[i]:
            if st.button(lbl,key=f"qp_{i}",use_container_width=True):
                st.session_state.chat_history.append({"role":"user","content":prompt})
                with st.spinner("🤖 Thinking..."):
                    resp = chat_with_fitbuddy(prompt,{**data["user"],"streak":data.get("streak",0),"badges":data.get("badges",[])},st.session_state.chat_history)
                st.session_state.chat_history.append({"role":"assistant","content":resp})
                st.rerun()

    # ── ChatGPT-style scrollable chat ──
    chat_html = '<div class="chat-scroll-container" id="chatbox">'
    if not st.session_state.chat_history:
        chat_html += '<div style="text-align:center;padding:40px;color:rgba(255,255,255,0.3);"><div style="font-size:3rem">💬</div><div>Ask FitBuddy anything about fitness, nutrition, boss strategies...</div></div>'
    for msg in st.session_state.chat_history:
        if msg["role"]=="user":
            chat_html += f'<div class="chat-user">👤 {msg["content"]}</div>'
        else:
            chat_html += f'<div class="chat-bot">🦸 {msg["content"]}</div>'
    chat_html += '</div><script>var c=document.getElementById("chatbox");if(c)c.scrollTop=c.scrollHeight;</script>'
    st.markdown(chat_html, unsafe_allow_html=True)

    # ── Input row — submits on Enter OR button ──
    col_inp, col_btn, col_clr = st.columns([6,1,1])
    with col_inp:
        user_input = st.text_input("", placeholder="Type your message & press Enter... 💬",
                                   label_visibility="collapsed", key="chat_input")
    with col_btn:
        send_btn = st.button("🚀", key="send_btn", use_container_width=True)
    with col_clr:
        if st.button("🗑️", key="clr_btn", use_container_width=True):
            st.session_state.chat_history = []; st.rerun()

    if (send_btn or user_input) and "_last_msg" not in st.session_state:
        st.session_state["_last_msg"] = ""

    if user_input and user_input != st.session_state.get("_last_msg", ""):
        st.session_state["_last_msg"] = user_input
        st.session_state.chat_history.append({"role":"user","content":user_input})
        with st.spinner("🤖 FitBuddy is thinking..."):
            resp = chat_with_fitbuddy(user_input,{**data["user"],"streak":data.get("streak",0),"badges":data.get("badges",[])},st.session_state.chat_history)
        st.session_state.chat_history.append({"role":"assistant","content":resp})
        st.rerun()


# ═══════════════════════════════════════════════
# PAGE: PROGRESS
# ═══════════════════════════════════════════════
elif st.session_state.page == "progress":
    st.markdown("<h1 style='color:#fff;font-family:Fredoka One,cursive;'>📊 Progress Dashboard</h1>", unsafe_allow_html=True)
    data = st.session_state.data
    weekly_df = get_weekly_data(data)

    c1,c2,c3,c4 = st.columns(4)
    for col,icon,val,label in [(c1,"📅",len(data.get("checkins",{})),"Active Days"),(c2,"🏋️",len(data.get("workouts",[])),"Workouts"),(c3,"⭐",f"Lv.{data['user'].get('level',1)}","Level"),(c4,"💀",len(data.get("defeated_bosses",[])),"Bosses")]:
        with col: st.markdown(f'<div class="stat-card"><span class="stat-icon">{icon}</span><div class="stat-value">{val}</div><div class="stat-label">{label}</div></div>',unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    cm, cr = st.columns(2)
    with cm:
        st.markdown("<h3 style='color:#fff;'>😊 Mood & Energy</h3>",unsafe_allow_html=True)
        fig2 = go.Figure()
        for key,color,name in [("mood","#c800ff","Mood"),("energy","#00c8ff","Energy")]:
            fig2.add_trace(go.Scatter(x=weekly_df["date"],y=weekly_df[key],mode="lines+markers",name=name,line=dict(color=color,width=3),marker=dict(size=12,color=color)))
        fig2.update_layout(plot_bgcolor="rgba(0,0,0,0)",paper_bgcolor="rgba(0,0,0,0)",font=dict(color="rgba(255,255,255,0.7)"),legend=dict(font=dict(color="#fff")),yaxis=dict(range=[0,6],showgrid=True,gridcolor="rgba(255,255,255,0.05)"),xaxis=dict(showgrid=False),margin=dict(l=10,r=10,t=10,b=10),height=260)
        st.plotly_chart(fig2,use_container_width=True, config={'displayModeBar': False})
    with cr:
        st.markdown("<h3 style='color:#fff;'>🎯 Fitness Radar</h3>",unsafe_allow_html=True)
        fig3 = go.Figure(data=go.Scatterpolar(
            r=[int(weekly_df["active"].sum()),int(weekly_df["workout_done"].sum()),
               min(weekly_df["mood"].mean() if weekly_df["mood"].sum()>0 else 2.5,5),
               min(data.get("streak",0),7),min(len(data.get("badges",[])),7),min(len(data.get("defeated_bosses",[])),6)],
            theta=["Active","Workouts","Mood","Streak","Badges","Bosses"],
            fill="toself",line=dict(color="#c800ff",width=2),fillcolor="rgba(200,0,255,0.25)",
        ))
        fig3.update_layout(polar=dict(bgcolor="rgba(0,0,0,0)",radialaxis=dict(visible=True,range=[0,7],color="rgba(255,255,255,0.3)"),angularaxis=dict(color="rgba(255,255,255,0.6)")),paper_bgcolor="rgba(0,0,0,0)",font=dict(color="rgba(255,255,255,0.7)"),margin=dict(l=30,r=30,t=30,b=30),height=260)
        st.plotly_chart(fig3,use_container_width=True, config={'displayModeBar': False})

    st.markdown("<h3 style='color:#fff;font-family:Fredoka One,cursive;'>🤖 AI Weekly Report</h3>",unsafe_allow_html=True)
    if st.button("📊 Generate AI Report",use_container_width=True):
        with st.spinner("🤖 Analyzing..."):
            analysis = analyze_progress({**data["user"],"streak":data.get("streak",0)},weekly_df.to_dict("records"))
        st.markdown(f'<div style="background:rgba(255,255,255,0.06);border:1px solid rgba(255,255,255,0.12);border-radius:20px;padding:24px;color:rgba(255,255,255,0.9);line-height:1.8;">🦸 {analysis.replace(chr(10),"<br>")}</div>',unsafe_allow_html=True)


# ═══════════════════════════════════════════════
# PAGE: MISSIONS
# ═══════════════════════════════════════════════
elif st.session_state.page == "missions":
    st.markdown("<h1 style='color:#fff;font-family:Fredoka One,cursive;'>🎯 Daily Missions</h1>", unsafe_allow_html=True)
    data = st.session_state.data
    m2x = "🎯" in st.session_state.active_powerups
    if m2x: st.markdown('<div class="quote-box" style="border-color:#ffd200;">🎯 MISSION MASTER — All mission XP doubled! 🚀</div>',unsafe_allow_html=True)

    missions = st.session_state.daily_missions
    total_xp = sum(m["xp"]*(2 if m2x else 1) for m in missions)
    earned_xp = sum(m["xp"]*(2 if m2x else 1) for m in missions if m["id"] in st.session_state.missions_done)
    pct = (earned_xp/total_xp*100) if total_xp else 0
    st.markdown(f'<div style="margin:16px 0;"><div style="display:flex;justify-content:space-between;color:#fff;margin-bottom:6px;"><span>⚡ Progress</span><span>{earned_xp}/{total_xp} XP</span></div><div class="xp-bar-container" style="height:24px;"><div class="xp-bar-fill" style="width:{pct}%"></div></div></div>',unsafe_allow_html=True)

    for mission in missions:
        done = mission["id"] in st.session_state.missions_done
        xp_val = mission["xp"] * (2 if m2x else 1)
        cm, cb = st.columns([4,1])
        with cm:
            st.markdown(f'<div class="mission-card {"done" if done else ""}"><div><span style="font-size:1.6rem">{mission["icon"]}</span><span style="color:#fff;font-weight:800;margin-left:10px;">{mission["title"]}</span>{"<span style=color:#ffd200;font-size:.75rem;margin-left:8px;> 2x!</span>" if m2x else ""}</div><span style="color:#ffd200;font-weight:800;font-size:1.1rem">+{xp_val} XP</span></div>',unsafe_allow_html=True)
        with cb:
            if not done:
                if st.button("✅",key=f"m_{mission['id']}",use_container_width=True):
                    st.session_state.missions_done.add(mission["id"])
                    data = deal_boss_damage(data,15)
                    data, lu = add_xp(data,xp_val)
                    data, nb = check_and_award_badges(data)
                    save_data(data); st.session_state.data = data
                    msg = f"Mission Done! +{xp_val} XP! Boss -15 HP!"
                    if lu: msg += " LEVEL UP! 🆙"
                    show_celebration(msg); st.rerun()
            else:
                st.markdown("<div style='text-align:center;color:#00ff80;font-size:1.8rem;margin-top:6px;'>✅</div>",unsafe_allow_html=True)


# ═══════════════════════════════════════════════
# PAGE: BADGES
# ═══════════════════════════════════════════════
elif st.session_state.page == "badges":
    st.markdown("<h1 style='color:#ffd200;font-family:Fredoka One,cursive;'>🏆 Badge Collection</h1>", unsafe_allow_html=True)
    data = st.session_state.data
    earned = set(data.get("badges",[]))
    all_badges = {"💪 First Workout":"Complete your first workout","🔥 3-Day Streak":"Maintain a 3-day streak","⚡ 7-Day Warrior":"Maintain a 7-day streak","👑 30-Day Legend":"Maintain a 30-day streak","🏋️ 10 Workouts":"Complete 10 workouts","🌟 XP Rookie":"Earn 100 XP","🚀 XP Master":"Earn 1000 XP","🎯 Goal Setter":"Set your fitness goal"}
    st.markdown(f'<div class="quote-box" style="border-color:#ffd200;">🏆 Earned: <strong>{len(earned)}/{len(all_badges)}</strong> badges! {"🎊 ALL COLLECTED!" if len(earned)==len(all_badges) else ""}</div>',unsafe_allow_html=True)
    cols = st.columns(4)
    for i,(badge,desc) in enumerate(all_badges.items()):
        with cols[i%4]:
            if badge in earned:
                st.markdown(f'<div class="badge-item"><div style="font-size:2.2rem">{badge.split()[0]}</div><div style="color:#ffd200;font-weight:800;font-size:.85rem;margin-top:4px;">{" ".join(badge.split()[1:])}</div><div style="color:rgba(255,255,255,0.55);font-size:.72rem;margin-top:3px;">{desc}</div></div>',unsafe_allow_html=True)
            else:
                st.markdown(f'<div style="background:rgba(255,255,255,0.03);border:1px dashed rgba(255,255,255,0.1);border-radius:12px;padding:14px;text-align:center;opacity:0.45;margin:4px 0;"><div style="font-size:2rem">🔒</div><div style="color:rgba(255,255,255,0.4);font-size:.82rem;margin-top:4px;">{" ".join(badge.split()[1:])}</div><div style="color:rgba(255,255,255,0.25);font-size:.7rem;margin-top:3px;">{desc}</div></div>',unsafe_allow_html=True)


# ═══════════════════════════════════════════════
# PAGE: SETTINGS
# ═══════════════════════════════════════════════
elif st.session_state.page == "settings":
    st.markdown("<h1 style='color:#fff;font-family:Fredoka One,cursive;'>⚙️ Your Profile</h1>", unsafe_allow_html=True)
    data = st.session_state.data
    user = data["user"]
    col1, col2 = st.columns(2)
    with col1:
        name   = st.text_input("🦸 Hero Name",value=user.get("name",""))
        age    = st.number_input("🎂 Age",10,100,user.get("age",25))
        weight = st.number_input("⚖️ Weight (kg)",30,250,user.get("weight",70))
        height = st.number_input("📏 Height (cm)",100,250,user.get("height",170))
    with col2:
        goals = ["Lose Weight","Build Muscle","Stay Fit","Improve Endurance","Get Flexible","Build Strength","General Wellness"]
        goal = st.selectbox("🎯 Goal",goals,index=goals.index(user.get("goal","Stay Fit")) if user.get("goal") in goals else 2)
        st.markdown('<p style="color:rgba(255,255,255,0.5);font-size:.8rem;">Change avatar in 🛒 Power-Up Shop!</p>',unsafe_allow_html=True)
        st.markdown('<div style="background:rgba(0,200,255,0.1);border:1px solid rgba(0,200,255,0.2);border-radius:12px;padding:14px;margin-top:8px;"><div style="color:#00c8ff;font-weight:700;">🔑 Gemini API Status</div><div style="color:rgba(255,255,255,0.6);font-size:.82rem;margin-top:4px;">✅ Configured — gemini-2.0-flash</div></div>',unsafe_allow_html=True)

    if st.button("💾 Save Profile",use_container_width=True):
        user.update({"name":name,"age":age,"weight":weight,"height":height,"goal":goal})
        save_data(data); st.session_state.data = data
        show_celebration(f"Profile saved! LFG {name or 'Champion'}! 🎉"); st.rerun()

    st.markdown("<br><h3 style='color:#ff4500;'>⚠️ Danger Zone</h3>",unsafe_allow_html=True)
    if st.button("🔄 Reset All Data",use_container_width=True):
        import os
        if os.path.exists("user_data.json"): os.remove("user_data.json")
        for k in list(st.session_state.keys()): del st.session_state[k]
        st.rerun()
