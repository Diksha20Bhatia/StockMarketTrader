# Database Schema

PostgreSQL database schema for the Stock Investment Dashboard.

## Tables

### Core Tables
- **users**: User accounts and authentication
- **stocks**: Stock master data (Nifty 50/100/500)
- **prices_history**: Historical OHLCV data
- **fundamentals**: Fundamental metrics (PE, PB, ROE, etc.)
- **technical_indicators**: Technical analysis indicators

### Recommendations
- **recommendations**: AI-generated stock recommendations with scores
- **news**: News headlines with sentiment analysis

### Portfolio Management
- **portfolio**: User's current holdings
- **transactions**: Buy/sell transaction history
- **watchlist**: Stocks being tracked by users

### Investment Planning
- **investment_plans**: User's investment plans with capital and risk profile
- **investment_plan_recommendations**: AI-suggested allocations per plan

## Setup

1. Create PostgreSQL database:
```bash
createdb stock_dashboard
```

2. Run schema:
```bash
psql -d stock_dashboard -f schema.sql
```

3. Or use Alembic migrations:
```bash
cd ../backend
alembic upgrade head
```

## Indexes

Optimized indexes are created for:
- Stock price lookups by date
- User portfolio and transaction queries
- Recommendation filtering by type and date
- News sentiment analysis queries