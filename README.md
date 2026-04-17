# Remote Agent Telegram Bot

A Python-based Telegram bot that allows you to remotely execute commands on your server or local machine directly from your Telegram app. It includes a security layer with user authorization and command approval.

## Features

- **Command Execution**: Run any shell command remotely.
- **Natural Language Interpretation**: Simple mapping of natural language to specific scripts (e.g., "run llm", "list files").
- **Security Check**: Only authorized users (via `AUTHORIZED_USER_ID`) can interact with the bot.
- **Approval Flow**: Commands are staged and require a explicit "YES" from the user before execution.
- **Dual Support**: Includes both a standalone bot and a FastAPI-integrated version.

## Project Structure

- `telegram_bot.py`: Standalone Telegram bot with natural language command interpretation.
- `remote_agent.py`: FastAPI application integrated with the Telegram bot.
- `.env`: Configuration file for sensitive credentials.
- `requirements.txt`: Python dependencies.

## Setup

### 1. Requirements

Install the necessary Python packages:

```bash
pip install -r requirements.txt
```

### 2. Configuration

Create a `.env` file in the root directory with the following variables:

```env
BOT_TOKEN=your_telegram_bot_token
AUTHORIZED_USER_ID=your_telegram_user_id
POLL_TELEGRAM=1
```

- `BOT_TOKEN`: Get this from [@BotFather](https://t.me/botfather).
- `AUTHORIZED_USER_ID`: Your numeric Telegram user ID (you can get this from [@userinfobot](https://t.me/userinfobot)).
- `POLL_TELEGRAM`: Set to `1` to enable Telegram polling in the FastAPI version.

### 3. Usage

#### Run the standalone bot:
```bash
python telegram_bot.py
```

#### Run the FastAPI version (Uvicorn):
```bash
uvicorn remote_agent:app --reload
```

## Security Warning

⚠️ **Caution**: This bot allows remote command execution. Ensure only your ID is in `AUTHORIZED_USER_ID` and never share your `BOT_TOKEN`. Running arbitrary commands on your system can be dangerous.
