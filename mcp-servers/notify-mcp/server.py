#!/usr/bin/env python3
"""
Notify MCP Server
Exposes tools for sending alerts via Telegram and email.
"""

import asyncio
import os
import json
from typing import Dict, Any
from mcp.server import Server
from mcp.types import Tool, TextContent
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from telegram import Bot

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")
SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER", "")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")
EMAIL_FROM = os.getenv("EMAIL_FROM", "")

server = Server("notify-mcp")


async def send_telegram_message(message: str, chat_id: str = None) -> Dict[str, Any]:
    """
    Send a message via Telegram.
    
    Args:
        message: Message text
        chat_id: Chat ID (optional, uses default from env)
    
    Returns:
        Dict with send status
    """
    try:
        if not TELEGRAM_BOT_TOKEN:
            return {"error": "TELEGRAM_BOT_TOKEN not configured"}
        
        target_chat_id = chat_id or TELEGRAM_CHAT_ID
        if not target_chat_id:
            return {"error": "TELEGRAM_CHAT_ID not provided"}
        
        bot = Bot(token=TELEGRAM_BOT_TOKEN)
        await bot.send_message(chat_id=target_chat_id, text=message)
        
        return {
            "status": "success",
            "message": "Telegram message sent successfully",
            "chat_id": target_chat_id
        }
    except Exception as e:
        return {"error": str(e)}


def send_email(to_email: str, subject: str, body: str, html: bool = False) -> Dict[str, Any]:
    """
    Send an email notification.
    
    Args:
        to_email: Recipient email address
        subject: Email subject
        body: Email body
        html: Whether body is HTML
    
    Returns:
        Dict with send status
    """
    try:
        if not all([SMTP_USER, SMTP_PASSWORD, EMAIL_FROM]):
            return {"error": "Email credentials not configured"}
        
        msg = MIMEMultipart('alternative')
        msg['From'] = EMAIL_FROM
        msg['To'] = to_email
        msg['Subject'] = subject
        
        if html:
            msg.attach(MIMEText(body, 'html'))
        else:
            msg.attach(MIMEText(body, 'plain'))
        
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
            server.starttls()
            server.login(SMTP_USER, SMTP_PASSWORD)
            server.send_message(msg)
        
        return {
            "status": "success",
            "message": "Email sent successfully",
            "to": to_email
        }
    except Exception as e:
        return {"error": str(e)}


@server.list_tools()
async def list_tools() -> list[Tool]:
    """List available notification tools."""
    return [
        Tool(
            name="send_telegram_message",
            description="Send a message via Telegram",
            inputSchema={
                "type": "object",
                "properties": {
                    "message": {
                        "type": "string",
                        "description": "Message text to send"
                    },
                    "chat_id": {
                        "type": "string",
                        "description": "Telegram chat ID (optional)"
                    }
                },
                "required": ["message"]
            }
        ),
        Tool(
            name="send_email",
            description="Send an email notification",
            inputSchema={
                "type": "object",
                "properties": {
                    "to_email": {
                        "type": "string",
                        "description": "Recipient email address"
                    },
                    "subject": {
                        "type": "string",
                        "description": "Email subject"
                    },
                    "body": {
                        "type": "string",
                        "description": "Email body content"
                    },
                    "html": {
                        "type": "boolean",
                        "description": "Whether body is HTML",
                        "default": False
                    }
                },
                "required": ["to_email", "subject", "body"]
            }
        )
    ]


@server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    """Handle tool calls."""
    try:
        if name == "send_telegram_message":
            result = await send_telegram_message(
                arguments["message"],
                arguments.get("chat_id")
            )
        elif name == "send_email":
            result = send_email(
                arguments["to_email"],
                arguments["subject"],
                arguments["body"],
                arguments.get("html", False)
            )
        else:
            result = {"error": f"Unknown tool: {name}"}
        
        return [TextContent(
            type="text",
            text=json.dumps(result, indent=2)
        )]
    except Exception as e:
        return [TextContent(
            type="text",
            text=json.dumps({"error": str(e)}, indent=2)
        )]


async def main():
    """Run the MCP server."""
    from mcp.server.stdio import stdio_server
    
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            server.create_initialization_options()
        )


if __name__ == "__main__":
    asyncio.run(main())