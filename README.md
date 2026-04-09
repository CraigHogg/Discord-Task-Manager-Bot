🚀 Discord Task Tracker Bot

A lightweight Discord slash-command bot built in Python that helps users manage:

📥 Todos
📆 Weekly tasks
🔁 Recurring habits
🎯 Long-term goals

All data is stored locally using SQLite, with automated background processing for task resets.

✨ Features
📥 Inbox Todos
Create, list, complete, and delete todos
Add optional notes
Per-user isolation
Persistent storage
📆 Weekly Tasks
Track tasks for the current week
Mark tasks as complete
⏱ Auto-reset every Sunday at 23:59
Optional deadlines
Manual reset support
🔁 Recurring Tasks
Habit-style repeated tasks
Manual reset of completion state
Flexible interval system
🎯 Long-Term Goals
Track bigger objectives
Mark goals as complete
Clear completed goals
⚙️ Background Processing
Built with discord.ext.tasks
Handles scheduled resets automatically
No external cron jobs required
🛠 Tech Stack
Tech	Purpose
Python 3	Core language
discord.py	Bot + slash command handling
SQLite3	Persistent local database
Tasks API	Background scheduling
📦 Project Structure
tracker_bot.py     # Main bot logic, commands, background tasks
tracker.db         # SQLite database (auto-generated)
🚀 Getting Started
1️⃣ Prerequisites
Python 3.10+
A Discord bot token
2️⃣ Install Dependencies
pip install discord.py
3️⃣ Configure the Bot

Open tracker_bot.py and replace:

TOKEN = "Insert Token"

with your Discord bot token.

4️⃣ Run the Bot
python tracker_bot.py
🧾 Slash Commands
📥 Todos
/todo_add <text>
/todo_list
/todo_done <id>
/todo_remove <id>
/todo_note <id> <note>
/todo_clear
📆 Weekly Tasks
/week_add <text>
/week_view
/week_done <id>
/week_remove <id>
/week_clear
/week_task_deadline <id> <date>
🔁 Recurring Tasks
/recurring_task_add <text> <interval_days>
/recurring_task_list
/recurring_task_complete <id>
/recurring_task_remove <id>
/recurring_task_reset
/recurring_task_clear
🎯 Goals
/goal_add <text>
/goal_list
/goal_complete <id>
/goal_clear

📝 All responses are ephemeral (only visible to the user).

🧠 Design Decisions
User-scoped data via Discord user_id
SQLite chosen for simplicity and portability
Slash commands for modern Discord UX
Background scheduler for clean automation
🔮 Future Improvements
📊 Embed-based UI for cleaner task display
🔥 Task prioritisation system
⏰ Per-task reminders / notifications
🐘 PostgreSQL support
🧩 Modular architecture (commands/, db/, etc.)
🌐 Web dashboard (React / Flask)
📸 Screenshots (Coming Soon)

Add GIFs or screenshots here to show:

/todo_list
/week_view
recurring task flow
📌 Why This Project Exists

This project was built to:

Practice Discord bot development
Work with persistent storage (SQLite)
Implement background task scheduling
Build a real-world productivity tool

It also serves as a portfolio project demonstrating:

Clean Python structure
Automation
Practical problem-solving
