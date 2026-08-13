# News MCP Server

MCP server for searching and analyzing news headlines with sentiment analysis using NewsAPI and Google ADK.

## Features

- **News Search**: Search recent news headlines for stocks
- **Sentiment Analysis**: Analyze news sentiment using Google Gemini (BULLISH/NEUTRAL/BEARISH)
- **Combined**: Get news with automatic sentiment tagging

## Tools

### search_news
Search news headlines for a stock.

**Input:**
- `symbol` (string): Stock symbol
- `company_name` (string, optional): Company name for better results
- `limit` (integer, optional): Max articles (default: 10)

### analyze_sentiment
Analyze sentiment of news text.

**Input:**
- `text` (string): News headline or summary

**Output:**
```json
{
  "sentiment": "BULLISH",
  "score": 0.75,
  "reasoning": "Positive earnings report and growth outlook"
}
```

### get_news_with_sentiment
Get news with automatic sentiment analysis.

**Input:**
- `symbol` (string): Stock symbol
- `company_name` (string, optional): Company name
- `limit` (integer, optional): Max articles

**Output:**
```json
{
  "symbol": "RELIANCE.NS",
  "total_results": 45,
  "articles": [
    {
      "headline": "Reliance Q4 earnings beat estimates",
      "summary": "...",
      "source": "Economic Times",
      "url": "https://...",
      "published_at": "2026-07-26T10:00:00Z",
      "sentiment": "BULLISH",
      "sentiment_score": 0.8,
      "sentiment_reasoning": "Strong earnings performance"
    }
  ]
}
```

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set environment variables:
```bash
export NEWS_API_KEY=your_newsapi_key
export GOOGLE_API_KEY=your_google_api_key
```

3. Run the server:
```bash
python server.py
```

## Rate Limits

- **NewsAPI**: 100 requests/day (free tier)
- **Google Gemini**: Varies by plan

## Alternative News Sources

If NewsAPI limits are reached, consider:
- Moneycontrol RSS feeds
- Economic Times API
- Web scraping (with proper rate limiting)