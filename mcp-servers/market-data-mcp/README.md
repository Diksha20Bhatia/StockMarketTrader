# Market Data MCP Server

MCP server for fetching stock market data from Yahoo Finance and Alpha Vantage.

## Features

- **Current Price**: Get real-time stock prices with day change and volume
- **Price History**: Fetch historical OHLCV data for various time periods
- **Fundamentals**: Retrieve PE, PB, ROE, debt/equity, revenue growth, and more
- **Technical Indicators**: Calculate RSI, MACD, SMAs, support/resistance levels

## Tools

### get_stock_price
Get current stock price and day change.

**Input:**
- `symbol` (string): Stock symbol (e.g., 'RELIANCE' for NSE)

**Output:**
```json
{
  "symbol": "RELIANCE.NS",
  "current_price": 2450.50,
  "day_change": 25.30,
  "day_change_percent": 1.04,
  "volume": 5234567,
  "timestamp": "2026-07-27T12:00:00"
}
```

### get_price_history
Get historical OHLCV price data.

**Input:**
- `symbol` (string): Stock symbol
- `period` (string, optional): Time period (1mo, 6mo, 1y, 5y). Default: 1y

### get_fundamentals
Get fundamental metrics.

**Input:**
- `symbol` (string): Stock symbol

**Output:**
```json
{
  "symbol": "RELIANCE.NS",
  "pe_ratio": 28.5,
  "pb_ratio": 3.2,
  "roe": 0.12,
  "debt_to_equity": 0.45,
  "revenue_growth": 0.15,
  "market_cap": 16500000000000,
  "eps": 85.5,
  "dividend_yield": 0.003
}
```

### get_technical_indicators
Calculate technical indicators.

**Input:**
- `symbol` (string): Stock symbol
- `period` (string, optional): Time period for calculation. Default: 6mo

**Output:**
```json
{
  "symbol": "RELIANCE.NS",
  "rsi": 65.5,
  "macd": 12.5,
  "macd_signal": 10.2,
  "macd_histogram": 2.3,
  "sma_50": 2420.0,
  "sma_200": 2380.0,
  "support_level": 2400.0,
  "resistance_level": 2500.0
}
```

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set environment variables:
```bash
export ALPHA_VANTAGE_API_KEY=your_api_key_here
```

3. Run the server:
```bash
python server.py
```

## Usage with MCP Client

Add to your MCP client configuration:
```json
{
  "mcpServers": {
    "market-data": {
      "command": "python",
      "args": ["/path/to/market-data-mcp/server.py"]
    }
  }
}
```

## Rate Limits

- **Yahoo Finance**: ~2000 requests/hour (unofficial)
- **Alpha Vantage**: 5 requests/minute, 500/day (free tier)

## Notes

- Stock symbols for NSE should use `.NS` suffix (e.g., `RELIANCE.NS`)
- Stock symbols for BSE should use `.BO` suffix (e.g., `RELIANCE.BO`)
- The server automatically adds `.NS` suffix if not provided