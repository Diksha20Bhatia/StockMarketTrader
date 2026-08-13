#!/usr/bin/env python3
"""
Broker MCP Server (Manual Data Import)
Exposes tools for managing portfolio data from manual CSV/JSON imports.
Note: Groww does not provide a public API, so this server works with manually imported data.
"""

import asyncio
import os
import json
from typing import Dict, Any, List
from datetime import datetime
from mcp.server import Server
from mcp.types import Tool, TextContent
import sqlite3

# Database path for storing imported portfolio data
DB_PATH = os.getenv("BROKER_DB_PATH", "./broker_data.db")

server = Server("broker-mcp")


def init_db():
    """
    Initialize SQLite database for storing portfolio data.
    """
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS portfolio (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            stock_symbol TEXT NOT NULL,
            quantity REAL NOT NULL,
            entry_price REAL NOT NULL,
            entry_date TEXT NOT NULL,
            exit_price REAL,
            exit_date TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            stock_symbol TEXT NOT NULL,
            transaction_type TEXT NOT NULL,
            quantity REAL NOT NULL,
            price REAL NOT NULL,
            transaction_date TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.commit()
    conn.close()


def get_portfolio_holdings(user_id: str) -> Dict[str, Any]:
    """
    Get user's portfolio holdings from local database.
    Data is populated via manual CSV/JSON imports through the main API.
    
    Args:
        user_id: User identifier
    
    Returns:
        Dict with portfolio holdings
    """
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT stock_symbol, quantity, entry_price, entry_date, exit_price, exit_date
            FROM portfolio
            WHERE user_id = ?
            ORDER BY entry_date DESC
        ''', (user_id,))
        
        holdings = []
        total_invested = 0
        total_current_value = 0
        
        for row in cursor.fetchall():
            symbol, quantity, entry_price, entry_date, exit_price, exit_date = row
            invested_value = quantity * entry_price
            
            # For demo purposes, use entry_price as current_price if not sold
            # In production, this would fetch live prices
            current_price = exit_price if exit_price else entry_price
            current_value = quantity * current_price
            pnl = current_value - invested_value
            pnl_percent = (pnl / invested_value * 100) if invested_value > 0 else 0
            
            holdings.append({
                "symbol": symbol,
                "quantity": quantity,
                "average_price": entry_price,
                "current_price": current_price,
                "invested_value": invested_value,
                "current_value": current_value,
                "pnl": pnl,
                "pnl_percent": pnl_percent,
                "entry_date": entry_date,
                "exit_price": exit_price,
                "exit_date": exit_date
            })
            
            if not exit_date:
                total_invested += invested_value
                total_current_value += current_value
        
        conn.close()
        
        total_pnl = total_current_value - total_invested
        total_pnl_percent = (total_pnl / total_invested * 100) if total_invested > 0 else 0
        
        return {
            "user_id": user_id,
            "holdings": holdings,
            "total_invested": round(total_invested, 2),
            "total_current_value": round(total_current_value, 2),
            "total_pnl": round(total_pnl, 2),
            "total_pnl_percent": round(total_pnl_percent, 2),
            "note": "Data from manual imports. Use /api/data-import endpoints to update."
        }
    except Exception as e:
        return {"error": str(e)}


def get_order_history(user_id: str, start_date: str = None, end_date: str = None) -> Dict[str, Any]:
    """
    Get user's transaction history from local database.
    
    Args:
        user_id: User identifier
        start_date: Start date (YYYY-MM-DD)
        end_date: End date (YYYY-MM-DD)
    
    Returns:
        Dict with transaction history
    """
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        query = '''
            SELECT id, stock_symbol, transaction_type, quantity, price, transaction_date
            FROM transactions
            WHERE user_id = ?
        '''
        params = [user_id]
        
        if start_date:
            query += ' AND transaction_date >= ?'
            params.append(start_date)
        
        if end_date:
            query += ' AND transaction_date <= ?'
            params.append(end_date)
        
        query += ' ORDER BY transaction_date DESC'
        
        cursor.execute(query, params)
        
        transactions = []
        for row in cursor.fetchall():
            trans_id, symbol, trans_type, quantity, price, trans_date = row
            transactions.append({
                "transaction_id": f"TXN{trans_id:06d}",
                "symbol": symbol,
                "transaction_type": trans_type.upper(),
                "quantity": quantity,
                "price": price,
                "total_amount": quantity * price,
                "transaction_date": trans_date
            })
        
        conn.close()
        
        return {
            "user_id": user_id,
            "transactions": transactions,
            "count": len(transactions),
            "note": "Data from manual imports. Use /api/data-import endpoints to update."
        }
    except Exception as e:
        return {"error": str(e)}


@server.list_tools()
async def list_tools() -> list[Tool]:
    """List available broker tools."""
    return [
        Tool(
            name="get_portfolio_holdings",
            description="Get user's portfolio holdings from manually imported data (CSV/JSON exports from Groww)",
            inputSchema={
                "type": "object",
                "properties": {
                    "user_id": {
                        "type": "string",
                        "description": "User identifier"
                    }
                },
                "required": ["user_id"]
            }
        ),
        Tool(
            name="get_order_history",
            description="Get user's transaction history from manually imported data",
            inputSchema={
                "type": "object",
                "properties": {
                    "user_id": {
                        "type": "string",
                        "description": "User identifier"
                    },
                    "start_date": {
                        "type": "string",
                        "description": "Start date (YYYY-MM-DD)"
                    },
                    "end_date": {
                        "type": "string",
                        "description": "End date (YYYY-MM-DD)"
                    }
                },
                "required": ["user_id"]
            }
        )
    ]


@server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    """Handle tool calls."""
    try:
        if name == "get_portfolio_holdings":
            result = get_portfolio_holdings(arguments["user_id"])
        elif name == "get_order_history":
            result = get_order_history(
                arguments["user_id"],
                arguments.get("start_date"),
                arguments.get("end_date")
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
    # Initialize database on startup
    init_db()
    
    from mcp.server.stdio import stdio_server
    
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            server.create_initialization_options()
        )


if __name__ == "__main__":
    asyncio.run(main())
