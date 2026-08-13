#!/usr/bin/env python3
"""
News MCP Server
Exposes tools for searching and summarizing news headlines with sentiment analysis.
"""

import asyncio
import os
import json
from typing import Dict, Any, List
from datetime import datetime, timedelta
from mcp.server import Server
from mcp.types import Tool, TextContent
import requests
from newsapi import NewsApiClient

NEWS_API_KEY = os.getenv("NEWS_API_KEY", "")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")

server = Server("news-mcp")


def search_news(symbol: str, company_name: str = None, limit: int = 10) -> Dict[str, Any]:
    """
    Search news headlines for a stock.
    
    Args:
        symbol: Stock symbol
        company_name: Company name for better search results
        limit: Maximum number of articles
    
    Returns:
        Dict with news articles
    """
    try:
        if not NEWS_API_KEY:
            return {"error": "NEWS_API_KEY not configured"}
        
        newsapi = NewsApiClient(api_key=NEWS_API_KEY)
        
        # Search query
        query = company_name if company_name else symbol.replace('.NS', '').replace('.BO', '')
        
        # Get news from last 7 days
        from_date = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')
        
        # Search articles
        articles = newsapi.get_everything(
            q=query,
            from_param=from_date,
            language='en',
            sort_by='publishedAt',
            page_size=limit
        )
        
        if articles['status'] != 'ok':
            return {"error": "Failed to fetch news"}
        
        # Format results
        news_items = []
        for article in articles['articles']:
            news_items.append({
                "headline": article['title'],
                "summary": article['description'],
                "source": article['source']['name'],
                "url": article['url'],
                "published_at": article['publishedAt'],
                "sentiment": None  # Will be analyzed separately
            })
        
        return {
            "symbol": symbol,
            "total_results": articles['totalResults'],
            "articles": news_items
        }
    except Exception as e:
        return {"error": str(e)}


def analyze_sentiment(text: str) -> Dict[str, Any]:
    """
    Analyze sentiment of news text using Google ADK.
    
    Args:
        text: News headline or summary
    
    Returns:
        Dict with sentiment (BULLISH/NEUTRAL/BEARISH) and score
    """
    try:
        if not GOOGLE_API_KEY:
            return {"error": "GOOGLE_API_KEY not configured"}
        
        # Use Google Gemini for sentiment analysis
        import google.generativeai as genai
        
        genai.configure(api_key=GOOGLE_API_KEY)
        model = genai.GenerativeModel('gemini-pro')
        
        prompt = f"""
        Analyze the sentiment of the following stock market news headline.
        Classify it as BULLISH, NEUTRAL, or BEARISH.
        Also provide a sentiment score from -1.0 (very bearish) to +1.0 (very bullish).
        
        Headline: {text}
        
        Respond in JSON format:
        {{
            "sentiment": "BULLISH|NEUTRAL|BEARISH",
            "score": <number between -1.0 and 1.0>,
            "reasoning": "<brief explanation>"
        }}
        """
        
        response = model.generate_content(prompt)
        
        # Parse JSON from response
        import re
        json_match = re.search(r'\{[^}]+\}', response.text)
        if json_match:
            result = json.loads(json_match.group())
            return result
        else:
            return {"error": "Failed to parse sentiment analysis"}
    except Exception as e:
        return {"error": str(e)}


def get_news_with_sentiment(symbol: str, company_name: str = None, limit: int = 10) -> Dict[str, Any]:
    """
    Get news with sentiment analysis.
    
    Args:
        symbol: Stock symbol
        company_name: Company name
        limit: Maximum number of articles
    
    Returns:
        Dict with news articles including sentiment tags
    """
    try:
        # Get news
        news_result = search_news(symbol, company_name, limit)
        
        if "error" in news_result:
            return news_result
        
        # Analyze sentiment for each article
        for article in news_result['articles']:
            sentiment_result = analyze_sentiment(article['headline'])
            if "error" not in sentiment_result:
                article['sentiment'] = sentiment_result.get('sentiment')
                article['sentiment_score'] = sentiment_result.get('score')
                article['sentiment_reasoning'] = sentiment_result.get('reasoning')
        
        return news_result
    except Exception as e:
        return {"error": str(e)}


@server.list_tools()
async def list_tools() -> list[Tool]:
    """List available news tools."""
    return [
        Tool(
            name="search_news",
            description="Search news headlines for a stock symbol",
            inputSchema={
                "type": "object",
                "properties": {
                    "symbol": {
                        "type": "string",
                        "description": "Stock symbol"
                    },
                    "company_name": {
                        "type": "string",
                        "description": "Company name for better search results"
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of articles",
                        "default": 10
                    }
                },
                "required": ["symbol"]
            }
        ),
        Tool(
            name="analyze_sentiment",
            description="Analyze sentiment of news text (BULLISH/NEUTRAL/BEARISH)",
            inputSchema={
                "type": "object",
                "properties": {
                    "text": {
                        "type": "string",
                        "description": "News headline or summary to analyze"
                    }
                },
                "required": ["text"]
            }
        ),
        Tool(
            name="get_news_with_sentiment",
            description="Get news headlines with automatic sentiment analysis",
            inputSchema={
                "type": "object",
                "properties": {
                    "symbol": {
                        "type": "string",
                        "description": "Stock symbol"
                    },
                    "company_name": {
                        "type": "string",
                        "description": "Company name"
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of articles",
                        "default": 10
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
        if name == "search_news":
            result = search_news(
                arguments["symbol"],
                arguments.get("company_name"),
                arguments.get("limit", 10)
            )
        elif name == "analyze_sentiment":
            result = analyze_sentiment(arguments["text"])
        elif name == "get_news_with_sentiment":
            result = get_news_with_sentiment(
                arguments["symbol"],
                arguments.get("company_name"),
                arguments.get("limit", 10)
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