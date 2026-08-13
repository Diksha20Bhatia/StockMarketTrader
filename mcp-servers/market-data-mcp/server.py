#!/usr/bin/env python3
"""
Market Data MCP Server
Exposes tools for fetching stock prices, technical indicators, and fundamentals.
"""

import asyncio
import yfinance as yf
import pandas as pd
import pandas_ta as ta
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
import os
from mcp.server import Server
from mcp.types import Tool, TextContent
import json

# Alpha Vantage for additional data
from alpha_vantage.timeseries import TimeSeries
from alpha_vantage.fundamentaldata import FundamentalData

ALPHA_VANTAGE_API_KEY = os.getenv("ALPHA_VANTAGE_API_KEY", "")

server = Server("market-data-mcp")


def get_stock_price(symbol: str) -> Dict[str, Any]:
    """
    Get current stock price and day change.
    
    Args:
        symbol: Stock symbol (e.g., 'RELIANCE.NS' for NSE)
    
    Returns:
        Dict with current price, day change, volume
    """
    try:
        # Add .NS suffix for NSE stocks if not present
        if not symbol.endswith('.NS') and not symbol.endswith('.BO'):
            symbol = f"{symbol}.NS"
        
        stock = yf.Ticker(symbol)
        info = stock.info
        hist = stock.history(period="2d")
        
        if hist.empty:
            return {"error": f"No data found for {symbol}"}
        
        current_price = hist['Close'].iloc[-1]
        prev_close = hist['Close'].iloc[-2] if len(hist) > 1 else current_price
        day_change = current_price - prev_close
        day_change_percent = (day_change / prev_close) * 100
        
        return {
            "symbol": symbol,
            "current_price": round(float(current_price), 2),
            "day_change": round(float(day_change), 2),
            "day_change_percent": round(float(day_change_percent), 2),
            "volume": int(hist['Volume'].iloc[-1]),
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        return {"error": str(e)}


def get_price_history(symbol: str, period: str = "1y") -> Dict[str, Any]:
    """
    Get historical price data.
    
    Args:
        symbol: Stock symbol
        period: Time period (1mo, 6mo, 1y, 5y)
    
    Returns:
        Dict with OHLCV data
    """
    try:
        if not symbol.endswith('.NS') and not symbol.endswith('.BO'):
            symbol = f"{symbol}.NS"
        
        stock = yf.Ticker(symbol)
        hist = stock.history(period=period)
        
        if hist.empty:
            return {"error": f"No historical data found for {symbol}"}
        
        # Convert to list of dicts
        data = []
        for date, row in hist.iterrows():
            data.append({
                "date": date.strftime("%Y-%m-%d"),
                "open": round(float(row['Open']), 2),
                "high": round(float(row['High']), 2),
                "low": round(float(row['Low']), 2),
                "close": round(float(row['Close']), 2),
                "volume": int(row['Volume'])
            })
        
        return {
            "symbol": symbol,
            "period": period,
            "data": data
        }
    except Exception as e:
        return {"error": str(e)}


def get_fundamentals(symbol: str) -> Dict[str, Any]:
    """
    Get fundamental data for a stock.
    
    Args:
        symbol: Stock symbol
    
    Returns:
        Dict with PE, PB, ROE, debt/equity, etc.
    """
    try:
        if not symbol.endswith('.NS') and not symbol.endswith('.BO'):
            symbol = f"{symbol}.NS"
        
        stock = yf.Ticker(symbol)
        info = stock.info
        
        return {
            "symbol": symbol,
            "pe_ratio": info.get('trailingPE'),
            "pb_ratio": info.get('priceToBook'),
            "roe": info.get('returnOnEquity'),
            "debt_to_equity": info.get('debtToEquity'),
            "revenue_growth": info.get('revenueGrowth'),
            "promoter_holding": info.get('heldPercentInsiders'),  # Approximation
            "market_cap": info.get('marketCap'),
            "eps": info.get('trailingEps'),
            "dividend_yield": info.get('dividendYield'),
            "sector": info.get('sector'),
            "industry": info.get('industry')
        }
    except Exception as e:
        return {"error": str(e)}


def get_technical_indicators(symbol: str, period: str = "6mo") -> Dict[str, Any]:
    """
    Calculate technical indicators.
    
    Args:
        symbol: Stock symbol
        period: Time period for calculation
    
    Returns:
        Dict with RSI, MACD, SMAs, support/resistance
    """
    try:
        if not symbol.endswith('.NS') and not symbol.endswith('.BO'):
            symbol = f"{symbol}.NS"
        
        stock = yf.Ticker(symbol)
        hist = stock.history(period=period)
        
        if hist.empty:
            return {"error": f"No data found for {symbol}"}
        
        # Calculate indicators using pandas_ta
        hist.ta.rsi(length=14, append=True)
        hist.ta.macd(append=True)
        hist.ta.sma(length=50, append=True)
        hist.ta.sma(length=200, append=True)
        
        # Get latest values
        latest = hist.iloc[-1]
        
        # Calculate support and resistance (simplified)
        recent_data = hist.tail(20)
        support = float(recent_data['Low'].min())
        resistance = float(recent_data['High'].max())
        
        return {
            "symbol": symbol,
            "rsi": round(float(latest.get('RSI_14', 0)), 2) if pd.notna(latest.get('RSI_14')) else None,
            "macd": round(float(latest.get('MACD_12_26_9', 0)), 4) if pd.notna(latest.get('MACD_12_26_9')) else None,
            "macd_signal": round(float(latest.get('MACDs_12_26_9', 0)), 4) if pd.notna(latest.get('MACDs_12_26_9')) else None,
            "macd_histogram": round(float(latest.get('MACDh_12_26_9', 0)), 4) if pd.notna(latest.get('MACDh_12_26_9')) else None,
            "sma_50": round(float(latest.get('SMA_50', 0)), 2) if pd.notna(latest.get('SMA_50')) else None,
            "sma_200": round(float(latest.get('SMA_200', 0)), 2) if pd.notna(latest.get('SMA_200')) else None,
            "support_level": round(support, 2),
            "resistance_level": round(resistance, 2),
            "current_price": round(float(latest['Close']), 2)
        }
    except Exception as e:
        return {"error": str(e)}


@server.list_tools()
async def list_tools() -> list[Tool]:
    """List available market data tools."""
    return [
        Tool(
            name="get_stock_price",
            description="Get current stock price, day change, and volume for a given symbol",
            inputSchema={
                "type": "object",
                "properties": {
                    "symbol": {
                        "type": "string",
                        "description": "Stock symbol (e.g., 'RELIANCE' for NSE)"
                    }
                },
                "required": ["symbol"]
            }
        ),
        Tool(
            name="get_price_history",
            description="Get historical OHLCV price data for a stock",
            inputSchema={
                "type": "object",
                "properties": {
                    "symbol": {
                        "type": "string",
                        "description": "Stock symbol"
                    },
                    "period": {
                        "type": "string",
                        "description": "Time period: 1mo, 6mo, 1y, 5y",
                        "default": "1y"
                    }
                },
                "required": ["symbol"]
            }
        ),
        Tool(
            name="get_fundamentals",
            description="Get fundamental metrics (PE, PB, ROE, debt/equity, revenue growth, etc.)",
            inputSchema={
                "type": "object",
                "properties": {
                    "symbol": {
                        "type": "string",
                        "description": "Stock symbol"
                    }
                },
                "required": ["symbol"]
            }
        ),
        Tool(
            name="get_technical_indicators",
            description="Calculate technical indicators (RSI, MACD, SMAs, support/resistance)",
            inputSchema={
                "type": "object",
                "properties": {
                    "symbol": {
                        "type": "string",
                        "description": "Stock symbol"
                    },
                    "period": {
                        "type": "string",
                        "description": "Time period for calculation",
                        "default": "6mo"
                    }
                },
                "required": ["symbol"]
            }
        )
    ]


@server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    """Handle tool calls."""
    try:
        if name == "get_stock_price":
            result = get_stock_price(arguments["symbol"])
        elif name == "get_price_history":
            result = get_price_history(
                arguments["symbol"],
                arguments.get("period", "1y")
            )
        elif name == "get_fundamentals":
            result = get_fundamentals(arguments["symbol"])
        elif name == "get_technical_indicators":
            result = get_technical_indicators(
                arguments["symbol"],
                arguments.get("period", "6mo")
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