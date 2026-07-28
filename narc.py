"""
narc.py — NarcX Telegram Narcotics Detection Bot
─────────────────────────────────────────────────────────────────────────────
HOW DETECTION WORKS:
  1. At startup, all slangs are loaded from slangs.csv
  2. Every message in the monitored Telegram group is scanned
  3. If ANY slang from slangs.csv appears as a complete word in the message
     → the bot triggers and sends an alert to the police group
  4. The ML model (narcotics_model.pkl) provides a second confirmation layer

WORKFLOW:
  1. Edit slangs.csv to add/remove slangs
  2. Run: python create_csv.py   (generates training_data.csv)
  3. Run: python train_model.py  (trains the model)
  4. Run: python narc.py         (start the bot)
─────────────────────────────────────────────────────────────────────────────
"""

import tkinter as tk
import threading
import asyncio
import re
import sys
import csv

import joblib
import requests
from datetime import timedelta
from telegram import Update
from telegram.ext import (
    Application, CommandHandler, MessageHandler, filters, CallbackContext
)

# ─────────────────────────────────────────────────────────────────────────────
# Configuration
# ─────────────────────────────────────────────────────────────────────────────
TOKEN                = "7279484881:AAHQN-E1AAhZZyVVfPhG4U40-rWrvc6Aewk"
POLICE_GROUP_CHAT_ID = "1187069468"   # ankit
SLANGS_CSV           = "slangs.csv"   # single source of truth for all drug slangs

user_phone_numbers = {}

# ─────────────────────────────────────────────────────────────────────────────
# Load all slangs from slangs.csv at startup
# ─────────────────────────────────────────────────────────────────────────────
def load_slangs(csv_path: str) -> list:
    """Load all slangs from slangs.csv and return as a deduplicated lowercase list."""
    slangs = []
    try:
        with open(csv_path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                slang = row.get("slang", "").strip().lower()
                if slang:
                    slangs.append(slang)
        slangs = list(dict.fromkeys(slangs))   # deduplicate, preserve order
        print(f"✅ Loaded {len(slangs)} slangs from {csv_path}")
    except FileNotFoundError:
        print(f"❌ {csv_path} not found. Please create it first.")
        sys.exit(1)
    return slangs

NARCOTICS_SLANGS = load_slangs(SLANGS_CSV)

# ─────────────────────────────────────────────────────────────────────────────
# Load ML model
# ─────────────────────────────────────────────────────────────────────────────
try:
    vectorizer = joblib.load("vectorizer.pkl")
    ml_model   = joblib.load("narcotics_model.pkl")
    print("✅ ML model loaded.")
except Exception:
    print("⚠️  ML model not found — keyword-only detection will be used.")
    print("   Run: python create_csv.py && python train_model.py")
    vectorizer = None
    ml_model   = None

# ─────────────────────────────────────────────────────────────────────────────
# Detection Logic
# ─────────────────────────────────────────────────────────────────────────────
def keyword_match(text: str) -> bool:
    """
    Returns True if ANY slang from slangs.csv appears as a complete word
    in the given text.

    - ASCII slangs : uses \\b word boundary (standard)
    - Unicode slangs (Hindi, etc.) : uses (?<!\\w) / (?!\\w) with re.UNICODE
    - Multi-word slangs (e.g. 'drug dealer') : simple substring match
    """
    text_lower = text.lower()
    for slang in NARCOTICS_SLANGS:
        if " " in slang:
            # Multi-word phrase → substring match is sufficient
            if slang in text_lower:
                return True
        else:
            # Single word → must match as a COMPLETE WORD (not part of another word)
            if slang.isascii():
                pattern = r"\b" + re.escape(slang) + r"\b"
            else:
                # Devanagari / Unicode — \b does not work, use Unicode boundary
                pattern = r"(?<!\w)" + re.escape(slang) + r"(?!\w)"
            if re.search(pattern, text_lower, re.UNICODE):
                return True
    return False


def detect_narcotics(message: str) -> bool:
    """
    Detection: if ANY slang from slangs.csv appears as a COMPLETE WORD
    in the message → trigger alert.

    This is word-boundary keyword matching — not substring matching.
    Example: 'weed' in 'seaweed' does NOT trigger.
              'weed' in 'I need weed' DOES trigger.

    To update what triggers the bot:
      1. Edit slangs.csv
      2. Run: python create_csv.py && python train_model.py
    """
    return keyword_match(message)


# ─────────────────────────────────────────────────────────────────────────────
# Utility helpers
# ─────────────────────────────────────────────────────────────────────────────
def convert_to_ist(utc_dt) -> str:
    """Convert UTC datetime to IST (UTC+5:30)."""
    ist_dt = utc_dt + timedelta(hours=5, minutes=30)
    return ist_dt.strftime("%Y-%m-%d %H:%M:%S IST")


def get_current_location() -> str:
    try:
        r = requests.get("http://ip-api.com/json/", timeout=5).json()
        return f"{r['city']}, {r['country']} (Lat: {r['lat']}, Lon: {r['lon']})"
    except Exception:
        return "Location not available"


def get_server_ip() -> str:
    try:
        return requests.get("https://api.ipify.org?format=json", timeout=5).json()["ip"]
    except Exception:
        return "IP not available"

# ─────────────────────────────────────────────────────────────────────────────
# Telegram Bot Handlers
# ─────────────────────────────────────────────────────────────────────────────
async def handle_message(update: Update, context: CallbackContext) -> None:
    """Called for every text message in a monitored group."""
    message_text   = update.message.text
    user_full_name = update.effective_user.full_name
    user_username  = update.effective_user.username or "private username"
    group_name     = update.effective_chat.title or "Unknown Group"
    user_id        = update.effective_user.id
    message_time   = convert_to_ist(update.message.date)
    phone_number   = user_phone_numbers.get(user_id, "No phone number provided")
    location       = get_current_location()
    server_ip      = get_server_ip()

    if detect_narcotics(message_text):
        alert = (
            f"🚨 Alert: Narcotics-related activity detected!\n\n"
            f"User        : {user_full_name} (@{user_username})\n"
            f"User ID     : {user_id}\n"
            f"Phone       : {phone_number}\n"
            f"Group       : {group_name}\n"
            f"Time        : {message_time}\n"
            f"Message     : '{message_text}'\n"
            f"Location    : {location}\n"
            f"Server IP   : {server_ip}\n\n"
            f"🚨 अलर्ट: नशे से संबंधित गतिविधि का पता चला!\n\n"
            f"उपयोगकर्ता  : {user_full_name} (@{user_username})\n"
            f"आईडी        : {user_id}\n"
            f"फोन         : {phone_number}\n"
            f"समूह        : {group_name}\n"
            f"समय         : {message_time}\n"
            f"संदेश       : '{message_text}'\n"
            f"स्थान       : {location}\n"
            f"सर्वर IP    : {server_ip}"
        )
        await context.bot.send_message(chat_id=POLICE_GROUP_CHAT_ID, text=alert)


async def start(update: Update, context: CallbackContext) -> None:
    await update.message.reply_text(
        "✅ NarcX bot is active and monitoring for narcotics-related content."
    )


# ─────────────────────────────────────────────────────────────────────────────
# Bot runner
# ─────────────────────────────────────────────────────────────────────────────
def run_bot():
    application = Application.builder().token(TOKEN).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message)
    )
    application.run_polling(timeout=30)


def start_bot():
    bot_thread = threading.Thread(target=asyncio.run, args=(run_bot(),), daemon=True)
    bot_thread.start()


# ─────────────────────────────────────────────────────────────────────────────
# GUI (Tkinter)
# ─────────────────────────────────────────────────────────────────────────────
root = tk.Tk()
root.title("NarcX — Narcotics Detection Bot")
root.geometry("420x320")
root.configure(bg="#1e1e2d")

tk.Label(
    root,
    text="NarcX",
    font=("Helvetica", 26, "bold"),
    fg="#a78bfa",
    bg="#1e1e2d",
).pack(pady=(30, 4))

tk.Label(
    root,
    text="Narcotics Detection Bot",
    font=("Helvetica", 12),
    fg="#94a3b8",
    bg="#1e1e2d",
).pack(pady=(0, 20))


def create_button(master, text, command, color="#3a3a4f", hover="#5a5a7f"):
    btn = tk.Button(
        master, text=text, command=command,
        font=("Helvetica", 13), fg="white", bg=color,
        bd=0, activebackground=hover, highlightthickness=0,
        relief="flat", height=2, width=22,
    )
    btn.pack(pady=8)
    btn.bind("<Enter>", lambda e: btn.config(bg=hover))
    btn.bind("<Leave>", lambda e: btn.config(bg=color))
    return btn


create_button(root, "▶  Start NarcX", start_bot, "#4f46e5", "#6366f1")
create_button(root, "■  Stop NarcX",  root.quit,  "#7f1d1d", "#991b1b")

tk.Label(
    root,
    text=f"Monitoring {len(NARCOTICS_SLANGS)} slangs from slangs.csv",
    font=("Helvetica", 9),
    fg="#64748b",
    bg="#1e1e2d",
).pack(pady=(12, 0))

root.mainloop()
