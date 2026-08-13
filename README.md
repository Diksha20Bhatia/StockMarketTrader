# AI-Powered Stock Investment Dashboard

A personal AI-powered stock investment dashboard for Indian markets (NSE/BSE) with intelligent recommendations, portfolio tracking, and investment planning.

## Features

- **Daily AI Recommendations**: Long-term picks, short-term/swing trades, and stocks to avoid with AI scores (0-100)
- **Stock Detail View**: Comprehensive fundamentals, technicals, news sentiment, and price charts
- **Portfolio & Watchlist**: Track your investments with real-time gain/loss calculations
- **Investment Planning**: AI-driven allocation suggestions based on risk profile
- **Recommendation History**: Backtest AI accuracy against actual price movements
- **Investment Simulator**: Project potential outcomes based on historical volatility

## Tech Stack

- **Frontend**: Next.js 14+ with React, TypeScript, Tailwind CSS, Recharts
- **Backend**: FastAPI (Python) with LangGraph orchestration
- **Database**: PostgreSQL
- **MCP Servers**: market-data-mcp, broker-mcp, news-mcp, notify-mcp
- **LLM**: Google ADK for news summarization and explanations
- **Data Sources**: Yahoo Finance, Alpha Vantage, NewsAPI
- **Broker Integration**: Groww

## Project Structure

```
stock-investment-dashboard/
├── frontend/              # Next.js frontend
├── backend/              # FastAPI backend
├── mcp-servers/          # MCP server implementations
│   ├── market-data-mcp/
│   ├── broker-mcp/
│   ├── news-mcp/
│   └── notify-mcp/
├── database/             # Database migrations and schema
└── docs/                 # Documentation
```

## Setup Instructions

See individual README files in each directory for detailed setup instructions.

## License

MIT