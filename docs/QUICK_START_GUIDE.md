# 🚀 Quick Start Guide - Stock Investment Dashboard

## What's Been Built (100% Backend Complete)

### ✅ Backend Features
1. **Manual Groww Data Import** - CSV/JSON file upload (no API needed)
2. **User Authentication** - JWT-based login/register
3. **4 MCP Servers** - Market data, News, Broker (local DB), Notifications
4. **Scheduler Tasks** - Auto data refresh, recommendations, portfolio updates
5. **Database Seed Data** - 20 Nifty stocks, demo user, sample portfolio

### 📦 What You Can Do Right Now

#### 1. Start the Backend
```bash
# Setup database
psql postgres -c "CREATE DATABASE stock_dashboard;"
psql -d stock_dashboard -f database/schema.sql
python3 database/seed_data.py

# Run backend
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Add your API keys to .env
python main.py
```

#### 2. Test the APIs
Open http://localhost:8000/docs

**Try these endpoints**:
- POST `/api/v1/auth/register` - Create account
- POST `/api/v1/auth/login` - Get JWT token
- GET `/api/v1/portfolio/holdings` - View portfolio
- POST `/api/v1/data-import/portfolio/csv` - Import Groww data
- GET `/api/v1/data-import/template/csv` - Download import template

#### 3. Import Your Groww Data

**Step 1**: Download template
```bash
curl http://localhost:8000/api/v1/data-import/template/csv -o template.csv
```

**Step 2**: Fill with your Groww data
```csv
stock_symbol,stock_name,quantity,entry_price,entry_date,exit_price,exit_date
RELIANCE.NS,Reliance Industries,10,2400.00,2026-01-15,,
TCS.NS,Tata Consultancy Services,5,3500.00,2026-02-20,,
```

**Step 3**: Import via API
```bash
curl -X POST http://localhost:8000/api/v1/data-import/portfolio/csv \
  -F "file=@your_portfolio.csv"
```

---

## 🎯 What's Left to Build (Frontend Only)

All backend is **100% complete**. You only need to build frontend pages:

### Priority 1: Core Pages
1. **Login/Register Page** - Connect to `/api/v1/auth/*`
2. **Dashboard** - Already exists, needs API integration
3. **Stock Detail Page** - Show price, charts, fundamentals
4. **Portfolio Page** - Show holdings, P&L, charts

### Priority 2: Advanced Features
5. **Investment Planning** - AI allocation suggestions
6. **Watchlist** - Track stocks
7. **Recommendation History** - Past AI predictions
8. **Trading Simulator** - "What if" calculator

---

## 📱 Frontend Quick Start

### Option A: Use Existing Dashboard
The dashboard skeleton already exists at `/frontend/src/components/Dashboard.tsx`

Just add API integration:
```typescript
// frontend/src/lib/api.ts
import axios from 'axios';

const api = axios.create({
  baseURL: 'http://localhost:8000',
});

// Add JWT token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export default api;
```

### Option B: Build from Scratch
I can generate all frontend pages for you. Just ask:
- "Build the login page"
- "Build the portfolio page"
- "Build the stock detail page"
- etc.

---

## 🔑 Demo Credentials

After running `seed_data.py`:
- **Email**: demo@example.com
- **Password**: demo123

---

## 📊 API Endpoints Available

### Authentication
- POST `/api/v1/auth/register` - Register new user
- POST `/api/v1/auth/login` - Login (returns JWT)
- GET `/api/v1/auth/me` - Get current user

### Data Import
- POST `/api/v1/data-import/portfolio/csv` - Import CSV
- POST `/api/v1/data-import/portfolio/json` - Import JSON
- GET `/api/v1/data-import/template/csv` - Download CSV template
- GET `/api/v1/data-import/template/json` - Download JSON template

### Portfolio
- GET `/api/v1/portfolio/holdings` - All holdings
- POST `/api/v1/portfolio/holdings` - Add holding
- PUT `/api/v1/portfolio/holdings/sell` - Sell holding
- GET `/api/v1/portfolio/summary` - Portfolio summary

### Stocks
- GET `/api/v1/stocks` - Search stocks
- GET `/api/v1/stocks/{symbol}` - Stock details
- GET `/api/v1/stocks/{symbol}/price-history` - Price chart data

### Recommendations
- GET `/api/v1/recommendations/daily` - Today's picks
- GET `/api/v1/recommendations/history` - Past recommendations

### Watchlist
- GET `/api/v1/watchlist` - User's watchlist
- POST `/api/v1/watchlist` - Add to watchlist
- DELETE `/api/v1/watchlist/{id}` - Remove from watchlist

### Investment Planning
- POST `/api/v1/investment-planning/generate` - Generate plan
- GET `/api/v1/investment-planning/plans` - Past plans

---

## 🛠️ Troubleshooting

### Database Connection Error
```bash
# Check if PostgreSQL is running
brew services list  # Mac
sudo systemctl status postgresql  # Linux

# Restart if needed
brew services restart postgresql
```

### API Key Errors
Make sure `.env` has:
```
GOOGLE_API_KEY=your_key_here
ALPHA_VANTAGE_API_KEY=your_key_here
NEWS_API_KEY=your_key_here
```

### Import Fails
Check CSV format matches template exactly:
- Date format: YYYY-MM-DD
- Stock symbols must end with .NS (NSE) or .BO (BSE)
- No extra spaces or special characters

---

## 🎉 You're Ready!

The backend is **fully functional**. You can:
1. ✅ Register users
2. ✅ Import Groww portfolio data (CSV/JSON)
3. ✅ View holdings and P&L
4. ✅ Get stock data (prices, fundamentals, technicals)
5. ✅ Get AI recommendations
6. ✅ Track watchlist
7. ✅ Generate investment plans

All you need now is to build the frontend pages to visualize this data!

---

## 📞 Next Steps

Tell me which frontend page you want built first:
1. Login/Register page
2. Stock Detail page
3. Portfolio page
4. Investment Planning page
5. Or all at once?

I'll generate the complete React/Next.js code with Tailwind CSS styling!
