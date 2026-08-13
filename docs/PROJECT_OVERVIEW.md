# AI-Powered Stock Investment Dashboard - Complete Project Overview

## Project Structure

```
stock-investment-dashboard/
├── frontend/                    # Next.js frontend application
│   ├── src/
│   │   ├── app/                # Next.js 14 App Router pages
│   │   ├── components/         # React components
│   │   ├── lib/               # Utilities and API clients
│   │   └── types/             # TypeScript type definitions
│   ├── public/                # Static assets
│   ├── package.json
│   └── tailwind.config.js
│
├── backend/                    # FastAPI backend
│   ├── app/
│   │   ├── api/               # API routes
│   │   │   └── v1/
│   │   │       ├── endpoints/ # Route handlers
│   │   │       └── router.py
│   │   ├── core/              # Core configuration
│   │   │   ├── config.py
│   │   │   └── security.py
│   │   ├── db/                # Database models
│   │   │   ├── models.py
│   │   │   ├── session.py
│   │   │   └── base.py
│   │   ├── services/          # Business logic
│   │   ├── agents/            # LangGraph AI agents
│   │   ├── mcp_client/        # MCP client integration
│   │   └── scheduler/         # Background tasks
│   ├── alembic/               # Database migrations
│   ├── main.py
│   └── requirements.txt
│
├── mcp-servers/                # MCP server implementations
│   ├── market-data-mcp/       # Stock data fetching
│   │   ├── server.py
│   │   ├── requirements.txt
│   │   └── README.md
│   ├── broker-mcp/            # Groww integration
│   │   ├── server.py
│   │   ├── requirements.txt
│   │   └── README.md
│   ├── news-mcp/              # News & sentiment
│   │   ├── server.py
│   │   ├── requirements.txt
│   │   └── README.md
│   └── notify-mcp/            # Notifications
│       ├── server.py
│       ├── requirements.txt
│       └── README.md
│
├── database/                   # Database schema
│   ├── schema.sql
│   └── README.md
│
├── docs/                       # Documentation
│   ├── API.md
│   ├── DEPLOYMENT.md
│   └── USER_GUIDE.md
│
├── .gitignore
└── README.md
```

## FastAPI Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login and get JWT token
- `POST /api/auth/refresh` - Refresh access token
- `GET /api/auth/me` - Get current user info

### Dashboard & Recommendations
- `GET /api/recommendations` - Get daily ranked lists (Long-Term, Short-Term, Avoid)
- `GET /api/recommendations/history` - Get historical recommendations
- `GET /api/recommendations/{stock_id}` - Get recommendations for specific stock

### Stock Data
- `GET /api/stocks` - List all stocks (Nifty 50/100/500)
- `GET /api/stocks/{symbol}` - Get stock details
- `GET /api/stocks/{symbol}/price` - Get current price
- `GET /api/stocks/{symbol}/history` - Get price history (1M/6M/1Y/5Y)
- `GET /api/stocks/{symbol}/fundamentals` - Get fundamental metrics
- `GET /api/stocks/{symbol}/technicals` - Get technical indicators
- `GET /api/stocks/{symbol}/news` - Get news with sentiment

### Portfolio Management
- `GET /api/portfolio` - Get user's portfolio summary
- `GET /api/portfolio/holdings` - Get all holdings
- `POST /api/portfolio/transactions` - Add buy/sell transaction
- `GET /api/portfolio/transactions` - Get transaction history
- `GET /api/portfolio/performance` - Get portfolio performance metrics

### Watchlist
- `GET /api/watchlist` - Get user's watchlist
- `POST /api/watchlist` - Add stock to watchlist
- `DELETE /api/watchlist/{symbol}` - Remove from watchlist

### Investment Planning
- `POST /api/investment-plan` - Generate AI investment plan
- `GET /api/investment-plan/history` - Get past plans
- `POST /api/investment-plan/simulate` - Run "what if" simulator
- `GET /api/investment-plan/{plan_id}` - Get specific plan details

## Database Schema

### Core Tables

#### users
```sql
id, email, hashed_password, full_name, is_active, created_at, updated_at
```

#### stocks
```sql
id, symbol, name, sector, industry, exchange, isin, is_active, created_at, updated_at
```

#### prices_history
```sql
id, stock_id, date, open, high, low, close, volume, created_at
```

#### fundamentals
```sql
id, stock_id, date, pe_ratio, pb_ratio, roe, debt_to_equity, revenue_growth,
promoter_holding, market_cap, eps, dividend_yield, created_at
```

#### technical_indicators
```sql
id, stock_id, date, rsi, macd, macd_signal, macd_histogram, sma_50, sma_200,
support_level, resistance_level, created_at
```

### Recommendation Tables

#### recommendations
```sql
id, stock_id, date, recommendation_type (LONG_TERM/SHORT_TERM/AVOID),
score (0-100), explanation, fundamental_score, technical_score, sentiment_score,
target_price, stop_loss, holding_duration, expected_cagr, created_at
```

#### news
```sql
id, stock_id, headline, summary, source, url, sentiment (BULLISH/NEUTRAL/BEARISH),
sentiment_score, published_at, created_at
```

### Portfolio Tables

#### portfolio
```sql
id, user_id, stock_id, quantity, average_buy_price, total_invested,
created_at, updated_at
```

#### transactions
```sql
id, user_id, stock_id, transaction_type (BUY/SELL), quantity, price,
total_amount, transaction_date, notes, created_at
```

#### watchlist
```sql
id, user_id, stock_id, added_at
```

### Investment Planning Tables

#### investment_plans
```sql
id, user_id, total_capital, monthly_sip, risk_profile (CONSERVATIVE/BALANCED/AGGRESSIVE),
long_term_allocation_percent, short_term_allocation_percent, created_at
```

#### investment_plan_recommendations
```sql
id, plan_id, stock_id, recommended_amount, allocation_percent,
recommendation_type, created_at
```

## MCP Server Definitions

### 1. market-data-mcp

**Purpose**: Fetch stock prices, technical indicators, and fundamentals

**Tools**:
- `get_stock_price(symbol)` - Current price, day change, volume
- `get_price_history(symbol, period)` - Historical OHLCV data
- `get_fundamentals(symbol)` - PE, PB, ROE, debt/equity, etc.
- `get_technical_indicators(symbol, period)` - RSI, MACD, SMAs, support/resistance

**Data Sources**: Yahoo Finance, Alpha Vantage

### 2. broker-mcp

**Purpose**: Fetch portfolio holdings and order history from Groww

**Tools**:
- `get_portfolio_holdings(user_id)` - Current holdings with P&L
- `get_order_history(user_id, start_date, end_date)` - Transaction history

**Note**: Groww API integration pending (placeholder implementation)

### 3. news-mcp

**Purpose**: Search and analyze news with sentiment

**Tools**:
- `search_news(symbol, company_name, limit)` - Search news headlines
- `analyze_sentiment(text)` - Analyze sentiment (BULLISH/NEUTRAL/BEARISH)
- `get_news_with_sentiment(symbol, company_name, limit)` - Combined search + sentiment

**Data Sources**: NewsAPI, Google Gemini for sentiment

### 4. notify-mcp

**Purpose**: Send alerts via Telegram and email

**Tools**:
- `send_telegram_message(message, chat_id)` - Send Telegram notification
- `send_email(to_email, subject, body, html)` - Send email notification

## Configuration Details

### Watchlist Scope
- Limited to predefined list (Nifty 50/100/500)
- Users cannot add arbitrary stocks outside this list

### API Rate Limits
- **Yahoo Finance**: ~2000 requests/hour (unofficial)
- **Alpha Vantage**: 5 requests/min, 500/day (free tier)
- **NewsAPI**: 100 requests/day (free tier)
- **Google Gemini**: Varies by plan

### Broker Integration
- **Groww**: No public API available (placeholder implementation)
- Alternative: Manual CSV import or database storage

### LLM Provider
- **Google ADK (Gemini)** for:
  - News sentiment analysis
  - Plain-English explanations for stock scores
  - Investment recommendation reasoning

### Investment Guardrails
- Max 10% of capital per stock (configurable)
- Max 25% of capital per sector (configurable)
- All suggestions clearly labeled as recommendations
- Timestamp every recommendation for backtesting

## Key Features Implementation Notes

### 1. Daily Recommendations
- Background scheduler runs at 09:00 IST daily
- Fetches latest data from MCP servers
- Calculates scores (0-100) based on:
  - Fundamental score (40%)
  - Technical score (30%)
  - Sentiment score (30%)
- Generates plain-English explanations via LLM
- Stores in `recommendations` table

### 2. Stock Detail View
- Real-time price from market-data-mcp
- Fundamentals cached daily
- Technical indicators calculated on-demand
- News fetched and sentiment-analyzed via news-mcp
- Charts rendered using Recharts/TradingView Lightweight Charts

### 3. Portfolio Tracking
- Unrealized P&L: (current_price - average_buy_price) × quantity
- Realized P&L: Calculated from sell transactions
- Sector allocation: Grouped by stock.sector
- Total value: Sum of (current_price × quantity)

### 4. Investment Planning
- LangGraph agent orchestrates:
  1. Fetch top recommendations
  2. Apply risk profile (Conservative: 80/20, Balanced: 70/30, Aggressive: 50/50)
  3. Allocate capital with diversification constraints
  4. Calculate target prices and stop-loss levels
  5. Generate holding duration estimates
- Output stored in `investment_plans` and `investment_plan_recommendations`

### 5. Recommendation History
- Every recommendation logged with timestamp
- Backtesting: Compare recommended target_price vs actual price movement
- Accuracy metrics: % of recommendations that met targets

### 6. Investment Simulator
- Uses historical volatility (std dev of returns)
- Monte Carlo simulation (1000 iterations)
- Shows range: worst case, expected, best case
- Clear disclaimer: "This is an estimate based on historical data"

## Next Steps

1. **Backend**: Implement remaining API endpoints and LangGraph agents
2. **Frontend**: Set up Next.js project and build components
3. **Integration**: Connect frontend to backend APIs
4. **Testing**: Unit tests, integration tests, E2E tests
5. **Deployment**: Docker containers, CI/CD pipeline
6. **Data Population**: Seed database with Nifty 50/100/500 stocks

## Development Workflow

1. Start MCP servers:
```bash
cd mcp-servers/market-data-mcp && python server.py &
cd mcp-servers/broker-mcp && python server.py &
cd mcp-servers/news-mcp && python server.py &
cd mcp-servers/notify-mcp && python server.py &
```

2. Start backend:
```bash
cd backend
python main.py
```

3. Start frontend:
```bash
cd frontend
npm run dev
```

4. Access:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs