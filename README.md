Markdown

## 🤖 Narcotics Detection Bot (NarcX)



**NarcX** is a **Telegram bot** designed to automatically monitor group chats for messages containing narcotics-related keywords in both English and Hindi. Upon detection, it instantly sends a detailed alert to a designated "Police Group Chat" with user, group, and message details, including location and timestamps.

This tool is intended for **educational, defensive, and authorized monitoring** purposes, specifically as a proof-of-concept for content filtering and real-time security alerting in group environments.

---

## 🚀 Features

* **Real-time Monitoring:** Scans all incoming text messages in groups for suspicious words.
* **Dual-Language Support:** Comprehensive keyword dictionaries for **English** and **Hindi**.
* **Instant Alerting:** Sends a formatted alert message to a predefined 'Police' chat ID.
* **Detailed Logging:** Captures the user's full name, username, ID, group name, message text, time (in **IST**), current server location, and server IP.
* **Graphical User Interface (GUI):** A simple Tkinter interface for starting and stopping the bot process.

---

## 🛠️ Prerequisites

Before running the bot, ensure you have the following installed:

1.  **Python 3.8+**
2.  The necessary Python libraries:

    ```bash
    pip install python-telegram-bot requests
    ```

---

## ⚙️ Setup and Configuration

### 1. Create a Telegram Bot

1.  Open Telegram and search for **BotFather**.
2.  Use the `/newbot` command to create a new bot.
3.  **BotFather** will give you an **API Token** (e.g., `7279484881:AAHQN-E1AAhZZyVVfPhG4U40-rWrvc6Aewk`).

### 2. Get the Police Group Chat ID

1.  Create a private or public Telegram group where you want to receive the alerts.
2.  Add your new bot to this group.
3.  You must find the Chat ID of this group (it will typically be a negative number, e.g., `-1187069468`).

### 3. Update the Code

Open your Python script and replace the placeholder values:


# Replace with your actual bot token from BotFather
TOKEN = "YOUR_BOT_TOKEN_HERE" 

# Replace with the Chat ID of the group where you want to receive alerts
POLICE_GROUP_CHAT_ID = "YOUR_POLICE_GROUP_CHAT_ID_HERE" 
💻 How to Run
Save the provided code as a Python file (e.g., narcx_bot.py).

# Execute the script:



python narcx_bot.py
A simple Tkinter GUI window will open.

Click the "Start NarcX" button to begin monitoring. The bot will now run in a separate thread.

Click the "Stop NarcX" button to close the application and stop the bot.

📝 Keyword Dictionaries
The bot uses extensive dictionaries for detection. You can easily add or modify words in the narcotics_words dictionary:

Python

narcotics_words = {
    "english": [
        "💊", "drugs", "cocaine", "weed", "maal", "buy", "deal", 
        # ... more English keywords
    ],
    "hindi": [
        "नशा", "ड्रग्स", "कोकीन", "गांजा", "भांग", "खरीद", "सौदा",
        # ... more Hindi keywords
    ]
}


# 🔒 Security and Disclaimer
For Educational Use Only: This code is shared for educational purposes, security research, and understanding defensive programming principles related to content filtering.

Compliance: Do not use this bot to violate any laws, Telegram's Terms of Service, or the privacy of users without explicit, informed consent. Unauthorized monitoring of communication channels may be illegal.

The location functions (get_current_location, get_server_ip) report the bot's server location for operational context.
