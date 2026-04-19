import json
import os
import random
from datetime import datetime, date, timedelta
import pandas as pd


DATA_FILE = "user_data.json"


def load_data() -> dict:
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return {
        "user": {
            "name": "",
            "age": 25,
            "weight": 70,
            "height": 170,
            "goal": "Stay Fit",
            "level": 1,
            "xp": 0,
            "coins": 0,
            "avatar": "🦸",
        },
        "checkins": {},
        "workouts": [],
        "badges": [],
        "streak": 0,
        "last_checkin": "",
        "missions": [],
    }


def save_data(data: dict):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2, default=str)


def calculate_streak(data: dict) -> int:
    checkins = data.get("checkins", {})
    if not checkins:
        return 0
    streak = 0
    check_date = date.today()
    while str(check_date) in checkins:
        streak += 1
        check_date -= timedelta(days=1)
    return streak


def add_xp(data: dict, xp_amount: int, reason: str = "") -> dict:
    data["user"]["xp"] = data["user"].get("xp", 0) + xp_amount
    data["user"]["coins"] = data["user"].get("coins", 0) + xp_amount // 2
    # Level up every 500 XP
    new_level = (data["user"]["xp"] // 500) + 1
    leveled_up = new_level > data["user"].get("level", 1)
    data["user"]["level"] = new_level
    return data, leveled_up


def check_and_award_badges(data: dict) -> list:
    """Returns list of newly earned badges."""
    new_badges = []
    existing = set(data.get("badges", []))
    streak = calculate_streak(data)
    total_workouts = len(data.get("workouts", []))
    xp = data["user"].get("xp", 0)

    badge_rules = {
        "🔥 3-Day Streak": streak >= 3,
        "⚡ 7-Day Warrior": streak >= 7,
        "💪 First Workout": total_workouts >= 1,
        "🏋️ 10 Workouts": total_workouts >= 10,
        "🌟 XP Rookie": xp >= 100,
        "🚀 XP Master": xp >= 1000,
        "🎯 Goal Setter": bool(data["user"].get("goal")),
        "👑 30-Day Legend": streak >= 30,
    }

    for badge, condition in badge_rules.items():
        if condition and badge not in existing:
            new_badges.append(badge)
            data["badges"].append(badge)

    return data, new_badges


MOTIVATIONAL_QUOTES = [
    "Every rep counts! You're building the best version of YOU! 🚀",
    "Your only competition is yesterday's you! 💪",
    "Sweat is just fat crying! Keep going! 🔥",
    "Champions are made in moments they want to quit but don't! ⚡",
    "You didn't come this far to only come this far! 🌟",
    "Pain is temporary, glory is forever! 👑",
    "One workout at a time, one day at a time! 🎯",
    "You are stronger than you think! 💥",
    "Make your body the sexiest outfit you own! 😎",
    "Fitness is not a destination, it's a way of life! 🌈",
]


def get_random_quote() -> str:
    return random.choice(MOTIVATIONAL_QUOTES)


def get_weekly_data(data: dict) -> pd.DataFrame:
    rows = []
    for i in range(6, -1, -1):
        d = date.today() - timedelta(days=i)
        key = str(d)
        checked_in = key in data.get("checkins", {})
        checkin = data["checkins"].get(key, {})
        rows.append({
            "date": d.strftime("%a"),
            "active": 1 if checked_in else 0,
            "workout_done": 1 if checkin.get("workout_done") else 0,
            "mood": checkin.get("mood", 0),
            "energy": checkin.get("energy", 0),
        })
    return pd.DataFrame(rows)


DAILY_MISSIONS = [
    {"id": "m1", "title": "Complete a workout", "xp": 50, "icon": "🏋️"},
    {"id": "m2", "title": "Drink 8 glasses of water", "xp": 30, "icon": "💧"},
    {"id": "m3", "title": "Walk 5000 steps", "xp": 40, "icon": "👟"},
    {"id": "m4", "title": "Sleep 7+ hours", "xp": 35, "icon": "😴"},
    {"id": "m5", "title": "Eat healthy meal", "xp": 25, "icon": "🥗"},
    {"id": "m6", "title": "10-min meditation", "xp": 20, "icon": "🧘"},
    {"id": "m7", "title": "No junk food today", "xp": 45, "icon": "🚫🍕"},
    {"id": "m8", "title": "Stretch for 15 minutes", "xp": 20, "icon": "🤸"},
]


def get_daily_missions() -> list:
    random.seed(str(date.today()))
    return random.sample(DAILY_MISSIONS, 4)
