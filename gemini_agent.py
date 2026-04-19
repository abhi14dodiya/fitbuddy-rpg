import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()

genai.configure(api_key=os.getenv("GEMINI_API_KEY", ""))

model = genai.GenerativeModel(os.getenv("GEMINI_MODEL", "gemini-2.0-flash"))

SYSTEM_PROMPT = """
You are FitBuddy 🦸 — a super fun, energetic, and encouraging AI fitness coach!
You talk like an exciting game character: use emojis, short punchy sentences, 
and always hype up the user. You give SPECIFIC, ADAPTIVE advice based on their data.

Rules:
- Always be positive and motivating
- Use emojis heavily 🔥💪⚡🌟
- Keep responses short (max 150 words) unless asked for a plan
- Adapt suggestions to the user's level, streak, and goals
- If user missed days, be understanding but re-energizing
- Use fun gamified language: "XP boost", "level up", "mission complete", etc.
"""


def chat_with_fitbuddy(user_message: str, user_context: dict, chat_history: list) -> str:
    """Send a message to FitBuddy and get a response."""
    try:
        user_info = f"""
User Profile:
- Name: {user_context.get('name', 'Champion')}
- Goal: {user_context.get('goal', 'Stay Fit')}
- Level: {user_context.get('level', 1)}
- XP: {user_context.get('xp', 0)}
- Current Streak: {user_context.get('streak', 0)} days
- Badges earned: {len(user_context.get('badges', []))}
- Age: {user_context.get('age', 25)}, Weight: {user_context.get('weight', 70)}kg
"""
        history_text = ""
        for msg in chat_history[-6:]:
            role = "User" if msg["role"] == "user" else "FitBuddy"
            history_text += f"{role}: {msg['content']}\n"

        full_prompt = f"{SYSTEM_PROMPT}\n\n{user_info}\n\nChat History:\n{history_text}\nUser: {user_message}\nFitBuddy:"

        response = model.generate_content(full_prompt)
        return response.text
    except Exception as e:
        return f"🤖 Oops! FitBuddy had a glitch! Error: {str(e)[:100]}. Check your API key!"


def generate_workout_plan(user_context: dict) -> str:
    """Generate a personalized workout plan."""
    prompt = f"""
{SYSTEM_PROMPT}

Generate a fun, energetic 7-day workout plan for:
- Goal: {user_context.get('goal', 'Stay Fit')}
- Level: {user_context.get('level', 1)} (Beginner=1-3, Intermediate=4-6, Advanced=7+)
- Age: {user_context.get('age', 25)}, Weight: {user_context.get('weight', 70)}kg

Format as a fun game quest with:
- Day name as a cool quest title
- 3-4 exercises with sets/reps
- XP reward for each day
- A motivational battle cry for each day!
Use emojis and make it feel like an adventure game!
"""
    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"⚠️ Could not generate plan: {str(e)[:100]}"


def generate_adaptive_tip(user_context: dict) -> str:
    """Generate an adaptive tip based on user's recent behavior."""
    streak = user_context.get('streak', 0)
    missed = user_context.get('missed_days', 0)

    if missed > 2:
        focus = "getting back on track after missing days"
    elif streak > 7:
        focus = "maintaining an amazing streak and leveling up intensity"
    elif streak == 0:
        focus = "starting fresh with small wins today"
    else:
        focus = "building momentum and consistency"

    prompt = f"""
{SYSTEM_PROMPT}

Give ONE super specific, actionable tip for a user focused on: {focus}
Their goal: {user_context.get('goal', 'Stay Fit')}
Level: {user_context.get('level', 1)}
Keep it under 60 words, make it punchy and exciting!
"""
    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return "💪 Every step forward counts! Start with just 5 minutes today — momentum builds!"


def analyze_progress(user_context: dict, weekly_data: list) -> str:
    """Analyze weekly progress and give insights."""
    prompt = f"""
{SYSTEM_PROMPT}

Analyze this user's week and give an encouraging, insightful summary:
- Active days this week: {sum(1 for d in weekly_data if d.get('active'))}
- Workouts completed: {sum(1 for d in weekly_data if d.get('workout_done'))}
- Current streak: {user_context.get('streak', 0)} days
- Goal: {user_context.get('goal', 'Stay Fit')}
- Level: {user_context.get('level', 1)}

Give a fun "Weekly Quest Report" with:
1. What they crushed 💥
2. One area to improve 🎯
3. Power-up challenge for next week 🚀
Under 120 words, use emojis!
"""
    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return "🌟 Keep going champion! Every workout is a win!"
