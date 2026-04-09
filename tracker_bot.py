import discord
from discord import app_commands
from discord.ext import commands, tasks
import sqlite3
from datetime import date, timedelta

# -----------------------------
# CONFIG
# -----------------------------
TOKEN = "Insert Token"

INTENTS = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=INTENTS)

# -----------------------------
# DATABASE
# -----------------------------
conn = sqlite3.connect("tracker.db")
cursor = conn.cursor()

def init_db():
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS todos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        title TEXT,
        completed INTEGER
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS weekly_tasks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        title TEXT,
        completed INTEGER,
        week_start TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS goals (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        title TEXT,
        active INTEGER
    )
    """)
    conn.commit()


# -----------------------------
# BACKGROUND TASKS
# -----------------------------
@tasks.loop(minutes=1)
async def weekly_reset_task():
    from datetime import datetime
    now = datetime.now()
    # Sunday is 6 in Python's weekday(), 23:59 is the target time
    if now.weekday() == 6 and now.hour == 23 and now.minute == 59:
        cursor.execute("DELETE FROM weekly_tasks")
        conn.commit()
        print("[Weekly Reset] All weekly tasks have been reset.")


# -----------------------------
# HELPERS
# -----------------------------
def get_week_start():
    today = date.today()
    return (today - timedelta(days=today.weekday())).strftime("%d-%m-%y")

def get_week_end():
    today = date.today()
    return (today + timedelta(days=(6 - today.weekday()))).strftime("%d-%m-%y")

def get_progress(done, total):
    if total == 0:
        return 0
    return done / total

def get_today():
    return date.today().strftime("%d-%m-%y")

def progress_bar(done, total, length=10):
    if total == 0:
        return "░" * length
    filled = int((done / total) * length)
    return "█" * filled + "░" * (length - filled)

# -----------------------------
# EVENTS
# -----------------------------

@bot.event
async def on_ready():
    await bot.tree.sync()
    if not weekly_reset_task.is_running():
        weekly_reset_task.start()
    print(f"Logged in as {bot.user}")

# -----------------------------
# TODO COMMANDS
# -----------------------------
@bot.tree.command(name="todo_add", description="Add an inbox todo")
async def todo_add(interaction: discord.Interaction, text: str):
    cursor.execute(
        "INSERT INTO todos (user_id, title, completed) VALUES (?, ?, 0)",
        (interaction.user.id, text)
    )
    conn.commit()
    await interaction.response.send_message(f"✅ Added todo: **{text}**", ephemeral=True)

@bot.tree.command(name="todo_list", description="List inbox todos")
async def todo_list(interaction: discord.Interaction):
    cursor.execute(
        "SELECT id, title, completed FROM todos WHERE user_id = ?",
        (interaction.user.id,)
    )
    rows = cursor.fetchall()

    embed = discord.Embed(title="🧠 Inbox Todos", color=0x5865F2)
    embed.description = f"**{get_today()}**"

    if not rows:
        embed.add_field(name="\u200b", value="No todos.", inline=False)
    else:
        for idx, r in enumerate(rows, 1):
            status = "☑" if r[2] else "▢"
            embed.add_field(
                name=f"{idx}. {status} {r[1]}",
                value="\u200b",
                inline=False
            )

    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="todo_done", description="Complete an inbox todo")
async def todo_done(interaction: discord.Interaction, todo_id: int):
    cursor.execute(
        "UPDATE todos SET completed = 1 WHERE id = ? AND user_id = ?",
        (todo_id, interaction.user.id)
    )
    conn.commit()
    await interaction.response.send_message("☑ Todo completed", ephemeral=True)

@bot.tree.command(name="todo_remove", description="Remove an inbox todo")
async def todo_remove(interaction: discord.Interaction, todo_id: int):
    cursor.execute(
        "DELETE FROM todos WHERE id = ? AND user_id = ?",
        (todo_id, interaction.user.id)
    )
    conn.commit()
    await interaction.response.send_message("🗑 Todo removed", ephemeral=True)

@bot.tree.command(name="todo_note", description="Add a note to an inbox todo")
async def todo_note(interaction: discord.Interaction, todo_id: int, note: str):
    cursor.execute(
        "SELECT title FROM todos WHERE id = ? AND user_id = ?",
        (todo_id, interaction.user.id)
    )
    result = cursor.fetchone()
    if result:
        # Remove any existing note (everything after ' - ')
        base_title = result[0].split(' - ')[0]
        new_title = f"{base_title} - {note}"
        cursor.execute(
            "UPDATE todos SET title = ? WHERE id = ? AND user_id = ?",
            (new_title, todo_id, interaction.user.id)
        )
        conn.commit()
        await interaction.response.send_message("📝 Note added to todo", ephemeral=True)
    else:
        await interaction.response.send_message("❌ Todo not found", ephemeral=True)

@bot.tree.command(name="todo_clear", description="Clear completed inbox todos")
async def todo_clear(interaction: discord.Interaction):
    cursor.execute(
        "DELETE FROM todos WHERE user_id = ?",
        (interaction.user.id,)
    )
    conn.commit()
    await interaction.response.send_message("🗑 Cleared all todos", ephemeral=True)

# -----------------------------
# WEEKLY COMMANDS
# -----------------------------
@bot.tree.command(name="week_add", description="Add a weekly task")
async def week_add(interaction: discord.Interaction, text: str):
    cursor.execute(
        "INSERT INTO weekly_tasks (user_id, title, completed, week_start) VALUES (?, ?, 0, ?)",
        (interaction.user.id, text, get_week_start())
    )
    conn.commit()
    await interaction.response.send_message(f"📆 Added weekly task: **{text}**", ephemeral=True)

@bot.tree.command(name="week_view", description="View this week's tasks")
async def week_view(interaction: discord.Interaction):
    ws = get_week_start()
    cursor.execute(
        "SELECT id, title, completed FROM weekly_tasks WHERE user_id = ? AND week_start = ?",
        (interaction.user.id, ws)
    )
    rows = cursor.fetchall()

    done = sum(1 for r in rows if r[2])
    total = len(rows)

    embed = discord.Embed(title="📆 This Week", color=0x57F287)
    embed.description = f"**{get_week_start()} - {get_week_end()}**"

    if not rows:
        embed.add_field(name="\u200b", value="No tasks for this week.", inline=False)
    else:
        for idx, r in enumerate(rows, 1):
            status = "☑" if r[2] else "▢"
            embed.add_field(
                name=f"{idx}. {status} {r[1]}",
                value="\u200b",
                inline=False
            )
        embed.add_field(
            name="Progress",
            value=f"{progress_bar(done, total)} {done}/{total}",
            inline=False
        )

    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="week_done", description="Complete a weekly task")
async def week_done(interaction: discord.Interaction, task_id: int):
    cursor.execute(
        "UPDATE weekly_tasks SET completed = 1 WHERE id = ? AND user_id = ?",
        (task_id, interaction.user.id)
    )
    conn.commit()
    await interaction.response.send_message("☑ Weekly task completed", ephemeral=True)

@bot.tree.command(name="week_remove", description="Remove a weekly task")
async def week_remove(interaction: discord.Interaction, task_id: int):
    cursor.execute(
        "DELETE FROM weekly_tasks WHERE id = ? AND user_id = ?",
        (task_id, interaction.user.id)
    )
    conn.commit()
    await interaction.response.send_message("🗑 Weekly task removed", ephemeral=True)

@bot.tree.command(name="week_clear", description="Clear completed weekly tasks")
async def week_clear(interaction: discord.Interaction):
    cursor.execute(
        "DELETE FROM weekly_tasks WHERE user_id = ?",
        (interaction.user.id,)
    )
    conn.commit()
    await interaction.response.send_message("🗑 Cleared all weekly tasks", ephemeral=True)

# New command to set deadline for weekly task
@bot.tree.command(name="week_task_deadline", description="Set a deadline for a weekly task" )
async def week_task_deadline(interaction: discord.Interaction, task_id: int, deadline: str):
    cursor.execute(
        "UPDATE weekly_tasks SET week_start = ? WHERE id = ? AND user_id = ?",
        (deadline, task_id, interaction.user.id)
    )
    conn.commit()
    await interaction.response.send_message(f"⏰ Deadline set to {deadline} for task {task_id}", ephemeral=True)
# -----------------------------
# GOAL COMMANDS
# -----------------------------
@bot.tree.command(name="goal_add", description="Add a long-term goal")
async def goal_add(interaction: discord.Interaction, text: str):
    cursor.execute(
        "INSERT INTO goals (user_id, title, active) VALUES (?, ?, 1)",
        (interaction.user.id, text)
    )
    conn.commit()
    await interaction.response.send_message(f"🎯 Added goal: **{text}**", ephemeral=True)

@bot.tree.command(name="goal_list", description="List active goals")
async def goal_list(interaction: discord.Interaction):
    cursor.execute(
        "SELECT id, title FROM goals WHERE user_id = ? AND active = 1",
        (interaction.user.id,)
    )
    rows = cursor.fetchall()

    embed = discord.Embed(title="🎯 Goals", color=0xFAA61A)

    if not rows:
        embed.description = "No active goals."
    else:
        for idx, r in enumerate(rows, 1):
            embed.add_field(
                name=f"{idx}. {r[1]}",
                value="\u200b",
                inline=False
            )

    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="goal_complete", description="Complete a goal")
async def goal_complete(interaction: discord.Interaction, goal_id: int):
    cursor.execute(
        "UPDATE goals SET active = 0 WHERE id = ? AND user_id = ?",
        (goal_id, interaction.user.id)
    )
    conn.commit()
    await interaction.response.send_message("✅ Goal marked as complete", ephemeral=True)

@bot.tree.command(name="goal_clear", description="Clear completed goals")
async def goal_clear(interaction: discord.Interaction):
    cursor.execute(
        "DELETE FROM goals WHERE user_id = ?",
        (interaction.user.id,)
    )
    conn.commit()
    await interaction.response.send_message("🗑 Cleared all goals", ephemeral=True)

# Recurring Tasks Commands / NEW

@bot.tree.command(name="recurring_task_add", description="Add a recurring task")
async def recurring_task_add(interaction: discord.Interaction, text: str, interval_days: int):
    cursor.execute(
        "INSERT INTO weekly_tasks (user_id, title, completed, week_start) VALUES (?, ?, 0, ?)",
        (interaction.user.id, text, get_week_start())
    )
    conn.commit()
    await interaction.response.send_message(f"🔁 Added recurring task: **{text}** every {interval_days} days", ephemeral=True)

@bot.tree.command(name="recurring_task_list", description="List recurring tasks")
async def recurring_task_list(interaction: discord.Interaction):
    cursor.execute(
        "SELECT id, title FROM weekly_tasks WHERE user_id = ?",
        (interaction.user.id,)
    )
    rows = cursor.fetchall()

    embed = discord.Embed(title="🔁 Recurring Tasks", color=0xFFAA00)

    if not rows:
        embed.description = "No recurring tasks."
    else:
        for idx, r in enumerate(rows, 1):
            embed.add_field(
                name=f"{idx}. {r[1]}",
                value="\u200b",
                inline=False
            )

    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="recurring_task_remove", description="Remove a recurring task")
async def recurring_task_remove(interaction: discord.Interaction, task_id: int):
    cursor.execute(
        "DELETE FROM weekly_tasks WHERE id = ? AND user_id = ?",
        (task_id, interaction.user.id)
    )
    conn.commit()
    await interaction.response.send_message("🗑 Removed recurring task", ephemeral=True)

@bot.tree.command(name="recurring_task_complete", description="Complete a recurring task")
async def recurring_task_complete(interaction: discord.Interaction, task_id: int):
    cursor.execute(
        "UPDATE weekly_tasks SET completed = 1 WHERE id = ? AND user_id = ?",
        (task_id, interaction.user.id)
    )
    conn.commit()
    await interaction.response.send_message("☑ Recurring task completed", ephemeral=True)

@bot.tree.command(name="recurring_task_clear", description="Clear all recurring tasks")
async def recurring_task_clear(interaction: discord.Interaction):
    cursor.execute(
        "DELETE FROM weekly_tasks WHERE user_id = ?",
        (interaction.user.id,)
    )
    conn.commit()
    await interaction.response.send_message("🗑 Cleared all recurring tasks", ephemeral=True)

@bot.tree.command(name="recurring_task_reset", description="Reset recurring tasks")
async def recurring_task_reset(interaction: discord.Interaction):
    cursor.execute(
        "UPDATE weekly_tasks SET completed = 0 WHERE user_id = ?",
        (interaction.user.id,)
    )
    conn.commit()
    await interaction.response.send_message("🔄 Recurring tasks have been reset", ephemeral=True)

# -----------------------------
# RUN
# -----------------------------
init_db()
bot.run(TOKEN)

# powershell code to run - py "c:\Users\User\Downloads\tracker_bot.py"