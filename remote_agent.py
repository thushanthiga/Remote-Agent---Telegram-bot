import subprocess
import asyncio
import os
from fastapi import FastAPI
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)
from dotenv import load_dotenv

load_dotenv()

# 🔐 REPLACE THIS
BOT_TOKEN = os.getenv("BOT_TOKEN")

# 🔐 OPTIONAL: restrict access (put your Telegram user ID here)
AUTHORIZED_USER_ID = int(os.getenv("AUTHORIZED_USER_ID"))  # replace with your ID

app = FastAPI()

# Store pending approvals
pending_commands = {}

# -------------------------------
# 🧠 EXECUTE COMMAND SAFELY
# -------------------------------
def run_command(cmd: str) -> str:
    try:
        subprocess.Popen(cmd, shell=True)
    except Exception as e:
        return f"❌ Error: {e}"
    return "🚀 Started in background"


# -------------------------------
# 🔐 AUTH CHECK
# -------------------------------
def is_authorized(user_id: int) -> bool:
    return user_id == AUTHORIZED_USER_ID


# -------------------------------
# 🤖 TELEGRAM HANDLERS
# -------------------------------
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_authorized(update.effective_user.id):
        return
    await update.message.reply_text("✅ Remote agent connected!")


async def run(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    if not is_authorized(user_id):
        return

    cmd = " ".join(context.args)

    if not cmd:
        await update.message.reply_text("⚠️ Usage: /run <command>")
        return

    # Save for approval
    pending_commands[user_id] = cmd

    await update.message.reply_text(
        f"⚠️ Approve command?\n\n{cmd}\n\nReply: YES or NO"
    )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    if not is_authorized(user_id):
        return

    text = update.message.text.lower()

    if user_id in pending_commands:
        if text == "yes":
            cmd = pending_commands.pop(user_id)

            await update.message.reply_text("⏳ Running...")

            output = run_command(cmd)

            await update.message.reply_text(f"💻 Output:\n{output[:4000]}")
        else:
            pending_commands.pop(user_id)
            await update.message.reply_text("❌ Cancelled")


# -------------------------------
# 🚀 TELEGRAM APP INIT
# -------------------------------
telegram_app = ApplicationBuilder().token(BOT_TOKEN).build()

telegram_app.add_handler(CommandHandler("start", start))
telegram_app.add_handler(CommandHandler("run", run))
telegram_app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))


# -------------------------------
# 🔄 START TELEGRAM + FASTAPI
# -------------------------------
@app.on_event("startup")
async def startup_event():
    if os.getenv("POLL_TELEGRAM") == "1":
        await telegram_app.initialize()
        await telegram_app.start()
        asyncio.create_task(telegram_app.updater.start_polling())


@app.on_event("shutdown")
async def shutdown_event():
    if os.getenv("POLL_TELEGRAM") == "1":
        await telegram_app.stop()