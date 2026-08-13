# Notify MCP Server

MCP server for sending notifications via Telegram and email.

## Features

- **Telegram**: Send messages to Telegram chat
- **Email**: Send email notifications via SMTP

## Tools

### send_telegram_message
Send a message via Telegram.

**Input:**
- `message` (string): Message text
- `chat_id` (string, optional): Telegram chat ID

**Output:**
```json
{
  "status": "success",
  "message": "Telegram message sent successfully",
  "chat_id": "123456789"
}
```

### send_email
Send an email notification.

**Input:**
- `to_email` (string): Recipient email
- `subject` (string): Email subject
- `body` (string): Email body
- `html` (boolean, optional): Whether body is HTML

## Setup

### Telegram

1. Create a bot via [@BotFather](https://t.me/botfather)
2. Get your bot token
3. Get your chat ID (send a message to your bot, then visit `https://api.telegram.org/bot<TOKEN>/getUpdates`)

### Email (Gmail)

1. Enable 2-factor authentication on your Google account
2. Generate an app password: https://myaccount.google.com/apppasswords
3. Use the app password in `SMTP_PASSWORD`

### Environment Variables

```bash
export TELEGRAM_BOT_TOKEN=your_bot_token
export TELEGRAM_CHAT_ID=your_chat_id
export SMTP_HOST=smtp.gmail.com
export SMTP_PORT=587
export SMTP_USER=your_email@gmail.com
export SMTP_PASSWORD=your_app_password
export EMAIL_FROM=your_email@gmail.com
```

## Run

```bash
pip install -r requirements.txt
python server.py
```