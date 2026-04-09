🚀 Discord Task Tracker Bot
A lightweight Discord slash-command bot built in Python that helps users manage their daily productivity directly within Discord.

All data is stored locally using SQLite, with automated background processing for task resets.

✨ Features
📥 Inbox Todos

Create, list, complete, and delete todos.
Add optional notes to your tasks.
Per-user data isolation (your tasks are yours alone).
Persistent storage across bot restarts.
📆 Weekly Tasks

Track tasks for the current week.
Mark tasks as complete.
⏱ Auto-reset every Sunday at 23:59.
Set optional deadlines.
Manual reset support.
🔁 Recurring Tasks

Habit-style repeated tasks.
Flexible interval system (e.g., every 3 days).
Manual reset of completion state.
🎯 Long-Term Goals

Track bigger objectives and milestones.
Mark goals as complete.
Clear completed goals easily.
⚙️ Background Processing

Built with discord.ext.tasks.
Handles scheduled resets automatically.
No external cron jobs required.
📝 Note: All bot responses are ephemeral (only visible to the user invoking the command) to keep your server channels clean!

🛠 Tech Stack
Technology	Purpose
Python 3	Core language
discord.py	Bot and slash command handling
SQLite3	Persistent local database
Tasks API	Background scheduling
📦 Project Structure
text
tracker_bot.py     # Main bot logic, commands, background tasks
tracker.db         # SQLite database (auto-generated on first run)
🚀 Getting Started
1️⃣ Prerequisites
Python 3.10+
A Discord bot token (Get one from the Discord Developer Portal)
2️⃣ Install Dependencies
bash
pip install discord.py
3️⃣ Configure the Bot
Open tracker_bot.py in your text editor and locate the token placeholder:

python
TOKEN = "Insert Token"
Replace "Insert Token" with your actual Discord bot token.

4️⃣ Run the Bot
bash
python tracker_bot.py
🧾 Slash Commands
📥 Todos
/todo_add <text> - Add a new todo item.
/todo_list - View your inbox.
/todo_done <id> - Mark a todo as complete.
/todo_remove <id> - Delete a todo.
/todo_note <id> <note> - Add a note to a specific todo.
/todo_clear - Remove all completed todos.
📆 Weekly Tasks
/week_add <text> - Add a task for this week.
/week_view - View your weekly tasks.
/week_done <id> - Mark a weekly task as complete.
/week_remove <id> - Delete a weekly task.
/week_clear - Clear all completed weekly tasks.
/week_task_deadline <id> <date> - Set a deadline for a task.
🔁 Recurring Tasks
/recurring_task_add <text> <interval_days> - Add a repeating habit.
/recurring_task_list - View recurring tasks.
/recurring_task_complete <id> - Mark task as done for the current interval.
/recurring_task_remove <id> - Delete a recurring task.
/recurring_task_reset - Manually reset the cycle.
/recurring_task_clear - Clear completed recurring tasks.
🎯 Goals
/goal_add <text> - Add a long-term goal.
/goal_list - View your goals.
/goal_complete <id> - Mark a goal as achieved.
/goal_clear - Remove completed goals from the list.
🧠 Design Decisions
User-Scoped Data: Uses Discord user_id to ensure everyone's lists remain private and isolated.
SQLite Storage: Chosen for simplicity, zero-configuration setup, and high portability.
Slash Commands: Utilized for modern, autocomplete-friendly Discord UX.
Background Scheduler: Keeps the bot self-contained without relying on OS-level cron jobs.
🔮 Future Improvements
 📊 Embed-based UI: Redesign task display with Discord Embeds for a cleaner look.
 🔥 Task Prioritization: Add a priority system to highlight urgent items.
 ⏰ Reminders: Per-task ping notifications.
 🐘 PostgreSQL Support: Database migration options for scaling.
 🧩 Modular Architecture: Separate code into /commands, /db, etc.
 🌐 Web Dashboard: A React / Flask frontend for task management outside of Discord.
📸 Screenshots (Coming Soon)
(Add GIFs or screenshots here to show:)

/todo_list
/week_view
Recurring task flow
📌 Why This Project Exists
This project was originally built to:

Practice Discord bot development.
Work with persistent local storage (SQLite).
Implement background task scheduling algorithms.
Build a genuinely useful, real-world productivity tool.
It serves as a portfolio project demonstrating:

Clean Python structure
Background automation
Practical problem-solving
