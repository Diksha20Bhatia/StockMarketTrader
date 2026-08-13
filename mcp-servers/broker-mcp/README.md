# Broker MCP Server (Groww Integration)

MCP server for fetching portfolio holdings and order history from Groww broker.

## Important Note

**Groww does not currently have a public API.** This server provides a placeholder implementation that returns mock data. When Groww releases their official API, this implementation should be updated with actual API calls.

## Alternative Approaches

1. **Manual CSV Import**: Users can download portfolio data from Groww and import it into the application
2. **Database Storage**: Store portfolio data in the application's database instead of fetching from broker
3. **Other Brokers**: Consider integrating with brokers that have public APIs:
   - Zerodha Kite API
   - Upstox API
   - Angel One API

## Tools

### get_portfolio_holdings
Get user's current portfolio holdings.

**Input:**
- `user_id` (string): User identifier

**Output:**
```json
{
  "user_id": "user123",
  "holdings": [
    {
      "symbol": "RELIANCE.NS",
      "quantity": 10,
      "average_price": 2400.00,
      "current_price": 2450.50,
      "invested_value": 24000.00,
      "current_value": 24505.00,
      "pnl": 505.00,
      "pnl_percent": 2.10
    }
  ],
  "total_invested": 24000.00,
  "total_current_value": 24505.00,
  "total_pnl": 505.00
}
```

### get_order_history
Get user's order history.

**Input:**
- `user_id` (string): User identifier
- `start_date` (string, optional): Start date (YYYY-MM-DD)
- `end_date` (string, optional): End date (YYYY-MM-DD)

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set environment variables (when API becomes available):
```bash
export GROWW_API_KEY=your_api_key
export GROWW_API_SECRET=your_api_secret
```

3. Run the server:
```bash
python server.py
```

## Migration to Real API

When Groww API becomes available:

1. Update `GROWW_BASE_URL` with actual API endpoint
2. Implement authentication flow
3. Replace mock data with actual API calls
4. Add error handling for API rate limits
5. Implement token refresh logic if needed