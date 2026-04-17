import subprocess
import os
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)
from dotenv import load_dotenv

load_dotenv()

# 🔐 ENV VARIABLES
BOT_TOKEN = os.getenv("BOT_TOKEN")
AUTHORIZED_USER_ID = int(os.getenv("AUTHORIZED_USER_ID"))

# 📁 Your project folder (VERY IMPORTANT)
PROJECT_DIR = "/Users/daakka/Documents/llm"

pending_commands = {}

# -------------------------------
# 🧠 NATURAL LANGUAGE → COMMAND
# -------------------------------
def interpret_command(text: str) -> str:
    text = text.lower()

    if "run llm" in text or "start llm" in text:
        return "./local_run.sh"

    elif "train model" in text:
        return "python train.py"

    elif "list files" in text:
        return "ls"

    elif "gpu" in text:
        return "nvidia-smi"

    elif "install requirements" in text:
        return "pip install -r requirements.txt"

    # fallback → treat as raw command
    return text


# -------------------------------
# ⚙️ EXECUTE COMMAND
# -------------------------------
def run_command(cmd: str) -> str:
    try:
        result = subprocess.check_output(
            cmd,
            shell=True,
            stderr=subprocess.STDOUT,
            cwd=PROJECT_DIR,   # 👈 ensures correct folder
        )
        return result.decode()
    except subprocess.CalledProcessError as e:
        return e.output.decode()


# -------------------------------
# 🔐 AUTH CHECK
# -------------------------------
def is_authorized(user_id: int) -> bool:
    return user_id == AUTHORIZED_USER_ID


# -------------------------------
# 🤖 HANDLERS
# -------------------------------
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_authorized(update.effective_user.id):
        return
    await update.message.reply_text("✅ Remote agent connected!")


# Optional: still allow /run command
async def run(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    if not is_authorized(user_id):
        return

    raw_input = " ".join(context.args)

    if not raw_input:
        await update.message.reply_text("⚠️ Usage: /run <command>")
        return

    cmd = interpret_command(raw_input)

    pending_commands[user_id] = cmd

    await update.message.reply_text(
        f"⚠️ I understood this as:\n\n{cmd}\n\nReply YES or NO"
    )


# Main chat handler (natural language)
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    if not is_authorized(user_id):
        return

    text = update.message.text.lower()

    # Approval flow
    if user_id in pending_commands:
        if text == "yes":
            cmd = pending_commands.pop(user_id)

            await update.message.reply_text("⏳ Running...")

            output = run_command(cmd)

            await update.message.reply_text(f"💻 Output:\n{output[:4000]}")
        else:
            pending_commands.pop(user_id)
            await update.message.reply_text("❌ Cancelled")
        return

    # 🧠 Natural language input
    cmd = interpret_command(text)

    pending_commands[user_id] = cmd

    await update.message.reply_text(
        f"⚠️ I understood this as:\n\n{cmd}\n\nApprove? YES or NO"
    )


# -------------------------------
# 🚀 MAIN
# -------------------------------
app = ApplicationBuilder().token(BOT_TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("run", run))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

print("🤖 Bot is running...")
app.run_polling()