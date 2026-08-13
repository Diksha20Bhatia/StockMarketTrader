# 🚀 Stock Investment Dashboard - Complete Setup Guide

## 📋 What Is This Project?

This is an **AI-powered stock investment dashboard** for Indian stock markets (NSE/BSE). Think of it as your personal investment assistant that:

- **Recommends stocks** daily based on AI analysis (which ones to buy for long-term, which for short-term trading, and which to avoid)
- **Tracks your portfolio** - shows how much profit or loss you're making on your investments
- **Plans your investments** - tells you how to split your money across different stocks based on your risk appetite (conservative, balanced, or aggressive)
- **Keeps history** - remembers all past recommendations so you can check if the AI was right
- **Simulates investments** - lets you see "what if I invest ₹X today" projections
- **Imports Groww data** - upload your Groww portfolio CSV/JSON files to track your real holdings

---

## ✅ What's Already Built (Implemented Features)

### 🎯 Backend (The Brain) - **100% COMPLETE**

#### ✅ **Fully Implemented**
1. **Database Structure** - All 11 tables created and ready:
   - `users` - User accounts with authentication
   - `stocks` - Stock information (Nifty 50/100/500)
   - `price_history` - Daily OHLCV price data
   - `fundamentals` - Company fundamentals (PE, PB, ROE, debt/equity, revenue growth, promoter holding)
   - `technical_indicators` - RSI, MACD, moving averages, support/resistance
   - `recommendations` - AI-generated stock recommendations with scores
   - `portfolio` - Your current stock holdings
   - `transactions` - Complete buy/sell transaction history
   - `watchlist` - Stocks you're tracking
   - `investment_plans` - AI-generated investment allocation plans
   - `price_alerts` - Price alert configurations

2. **API Endpoints** - **30+ working endpoints** organized in 6 routers:
   - **Auth Router**: Register, login, logout, get current user
   - **Stocks Router**: Get stocks, search, price history, fundamentals, technicals, news
   - **Portfolio Router**: View holdings, metrics, add/sell stocks, transaction history
   - **Watchlist Router**: Add/remove stocks, set price alerts
   - **Recommendations Router**: Get recommendations, history, accuracy metrics, generate new
   - **Investment Planning Router**: Generate plans, simulate investments
   - **Data Import Router**: Upload Groww CSV/JSON files, download templates

3. **AI Services** - **Fully Functional**:
   - **AI Analyzer**: Uses Google Gemini AI to analyze stocks and generate scores (0-100) with plain-English explanations
   - **Investment Planner**: Suggests capital allocation across stocks with safety rules (max 10% per stock, max 25% per sector)
   - **MCP Client**: Connects to all 4 MCP servers to fetch data

4. **Scheduler** - **Fully Configured**:
   - Daily price data refresh (3:30 PM IST)
   - Daily AI recommendation generation (6:00 AM IST)
   - Hourly portfolio value updates during market hours (9:15 AM - 3:15 PM IST)

5. **Authentication & Security** - **Production-Ready**:
   - JWT token-based authentication
   - Password hashing with bcrypt
   - Protected routes with user dependencies
   - Token expiration handling

6. **Manual Groww Data Import** - **Fully Implemented**:
   - Upload CSV or JSON files exported from Groww
   - Automatic stock creation if not in database
   - Transaction history tracking
   - Duplicate detection and update logic
   - Download CSV/JSON templates

#### ✅ **MCP Servers** (Data Fetchers) - **100% COMPLETE**
Think of these as specialized helpers that fetch different types of data:

1. **market-data-mcp** (Port 8001) - **Fully Functional**:
   - `get_stock_price()` - Current price and day change
   - `get_price_history()` - Historical OHLCV data
   - `get_fundamentals()` - PE, PB, ROE, debt/equity, revenue growth, promoter holding
   - `get_technical_indicators()` - RSI, MACD, 50/200 DMA, support/resistance

2. **news-mcp** (Port 8003) - **Fully Functional**:
   - `search_news()` - News headlines search
   - `analyze_sentiment()` - AI-powered sentiment analysis (BULLISH/NEUTRAL/BEARISH)
   - `get_news_with_sentiment()` - Combined news + sentiment

3. **broker-mcp** (Port 8002) - **Manual Data Mode**:
   - Uses SQLite database for local portfolio storage
   - `get_portfolio_holdings()` - From local DB (populated via CSV/JSON import)
   - `get_order_history()` - Transaction history from local DB
   - **No Groww API** - Manual file upload only

4. **notify-mcp** (Port 8004) - **Fully Functional**:
   - `send_telegram_message()` - Telegram notifications
   - `send_email()` - Email notifications

### 🎨 Frontend (What You See) - **100% COMPLETE**

#### ✅ **All Pages Implemented**
1. **Dashboard Page** (`/`) - **Complete**:
   - Three AI-scored lists: Long-term picks, Short-term picks, Stocks to avoid
   - Each stock shows score (0-100), current price, day change, AI explanation
   - Click any stock to view details
   - Loading states and error handling

2. **Stock Detail Page** (`/stocks/[symbol]`) - **Complete**:
   - Current price, day change, volume
   - Interactive price chart with timeframe toggle (1M/6M/1Y/5Y)
   - Fundamentals section (PE, PB, ROE, debt/equity, revenue growth, promoter holding)
   - Technical indicators (RSI, MACD, 50/200 DMA, support/resistance)
   - Recent news with sentiment tags (BULLISH/NEUTRAL/BEARISH)
   - Buy/Sell action buttons with quantity input
   - Add to watchlist button

3. **Portfolio Page** (`/portfolio`) - **Complete**:
   - Holdings table with stock, quantity, entry price, current price, P&L
   - Total portfolio value and overall P&L metrics
   - Sector allocation pie chart
   - Stock allocation bar chart
   - Transaction history table with show/hide toggle
   - Export portfolio data to CSV

4. **Watchlist Page** (`/watchlist`) - **Complete**:
   - Watchlist table with stock details and current prices
   - Add/remove stocks functionality
   - Quick buy action with quantity input
   - Price alerts setup (ABOVE/BELOW target price)
   - Export watchlist to CSV

5. **Recommendations Page** (`/recommendations`) - **Complete**:
   - Historical recommendations table
   - Date, stock, score, recommendation type, actual outcome
   - Accuracy metrics (overall, long-term, short-term accuracy)
   - Filter by date range, stock symbol, recommendation type
   - Performance charts (score vs actual return)
   - Accuracy by type bar chart

6. **Investment Planning Page** (`/planning`) - **Complete**:
   - Capital input form (total investable amount, monthly SIP)
   - Risk profile selector (Conservative/Balanced/Aggressive)
   - AI-generated allocation suggestions (long-term/short-term/cash)
   - Stock-wise investment amount recommendations with rationale
   - Diversification rules display (max % per stock/sector)
   - Expected returns calculator (conservative/moderate/optimistic)

7. **Trading Simulator Page** (`/simulator`) - **Complete**:
   - "What if I invest ₹X today" calculator
   - Stock selector with search functionality
   - Amount input field
   - Projected outcomes (conservative/moderate/optimistic scenarios)
   - Risk metrics display (volatility, historical avg return)
   - Visual bar chart for projected values
   - Comprehensive risk disclaimer

8. **Frontend-Backend Integration** - **Complete**:
   - Axios API client with JWT token management
   - Authentication hooks (useAuth, useStocks, usePortfolio)
   - Protected routes with middleware
   - Automatic token injection in requests
   - Error handling with automatic redirect on 401
   - Loading states in all components

9. **Styling & Design** - **Complete**:
   - Tailwind CSS for responsive design
   - Recharts for interactive charts
   - Beautiful UI with consistent design system
   - Mobile-responsive layout

---

## ⚠️ What's NOT Built Yet (Optional Enhancements)

### 🟡 **Nice-to-Have Features** (Not Critical)

1. **Unit Tests & Integration Tests**: No automated testing yet
2. **Docker Setup**: No containerization yet (but not required for local development)
3. **Deployment Configuration**: Not deployed anywhere (local development only)
4. **Database Migrations**: No Alembic migrations (schema.sql works for now)
5. **API Rate Limiting**: No rate limiting on endpoints
6. **Caching**: No Redis caching for frequently accessed data
7. **WebSocket Support**: No real-time price updates
8. **Mobile App**: No native mobile app (web app is mobile-responsive)
9. **Advanced Charts**: Using Recharts (TradingView Lightweight Charts not integrated)
10. **Backtesting**: No historical strategy backtesting feature

---

## 🛠️ What You Need to Install (Prerequisites)

### 1. **Python** (Version 3.10 or higher)
**What it is**: Programming language for the backend (the brain of the application)

**Check if you have it**:
```bash
python --version
# or
python3 --version
```

You should see something like `Python 3.10.x` or higher.

**Install if needed**:
- **Mac**: `brew install python@3.10`
- **Windows**: Download from [python.org](https://www.python.org/downloads/) and run the installer
- **Linux**: `sudo apt install python3.10`

---

### 2. **Node.js** (Version 18 or higher)
**What it is**: JavaScript runtime for the frontend (the user interface you see in your browser)

**Check if you have it**:
```bash
node --version
```

You should see something like `v18.x.x` or higher.

**Install if needed**:
- **Mac**: `brew install node`
- **Windows/Linux**: Download from [nodejs.org](https://nodejs.org/) and run the installer

---

### 3. **PostgreSQL** (Version 14 or higher)
**What it is**: Database to store all your data (stocks, prices, portfolio, recommendations, etc.)

**Check if you have it**:
```bash
psql --version
```

You should see something like `psql (PostgreSQL) 14.x` or higher.

**Install**:
- **Mac**: `brew install postgresql@14`
- **Windows**: Download from [postgresql.org](https://www.postgresql.org/download/) and run the installer
- **Linux**: `sudo apt install postgresql-14`

**Start PostgreSQL** (very important - the database must be running):
- **Mac**: `brew services start postgresql@14`
- **Linux**: `sudo systemctl start postgresql`
- **Windows**: Starts automatically after installation

**Verify it's running**:
```bash
psql postgres
# If you see a prompt like "postgres=#", it's working!
# Type \q to exit
```

---

### 4. **Git** (For version control)
**Check if you have it**:
```bash
git --version
```

**Install if needed**:
- **Mac**: `brew install git`
- **Windows**: Download from [git-scm.com](https://git-scm.com/)
- **Linux**: `sudo apt install git`

---

### 5. **API Keys** (Free accounts needed)

**Why do you need these?** The app fetches stock data, news, and uses AI to analyze stocks. These free services provide that data.

**Sign up for these free services** (takes 5-10 minutes total):

1. **Google AI (Gemini)** - For AI stock analysis:
   - Go to: [https://makersuite.google.com/app/apikey](https://makersuite.google.com/app/apikey)
   - Click "Create API Key"
   - Copy the key (looks like: `AIzaSyA...`)
   - Free tier: 60 requests/minute (more than enough)

2. **Alpha Vantage** - For stock fundamentals:
   - Go to: [https://www.alphavantage.co/support/#api-key](https://www.alphavantage.co/support/#api-key)
   - Enter your email and click "GET FREE API KEY"
   - Copy the key (looks like: `ABCD1234...`)
   - Free tier: 5 requests/min, 500/day

3. **NewsAPI** - For news headlines:
   - Go to: [https://newsapi.org/register](https://newsapi.org/register)
   - Sign up with your email
   - Copy the API key from your dashboard
   - Free tier: 100 requests/day

4. **Telegram Bot** (Optional, for price alerts):
   - Open Telegram and message [@BotFather](https://t.me/botfather)
   - Send `/newbot` and follow instructions
   - Copy the bot token (looks like: `123456:ABC-DEF...`)
   - To get your chat ID: Message your bot, then visit: `https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getUpdates`

**Keep these keys safe!** You'll need them in Step 3.

---

## 📝 Step-by-Step Setup Instructions

**Total Time**: 30-45 minutes (first time)

**What we'll do**:
1. Set up the database
2. Set up the backend (API server)
3. Set up 4 MCP servers (data fetchers)
4. Set up the frontend (web interface)
5. Load sample data
6. Test everything

---

### **Step 1: Open the Project Folder**

```bash
# Navigate to your project folder
cd StockMarketTrader

# Check you're in the right place
ls
# You should see: backend, frontend, mcp-servers, database, docs folders
```

---

### **Step 2: Set Up the Database**

**What we're doing**: Creating a database to store all your stock data, portfolio, recommendations, etc.

#### 2.1 Create Database
```bash
# Open PostgreSQL command line
psql postgres

# You should see a prompt like: postgres=#
# Now type these commands one by one:

CREATE DATABASE stock_dashboard;

# Create a user (optional, for security)
CREATE USER stock_user WITH PASSWORD 'your_password_here';
GRANT ALL PRIVILEGES ON DATABASE stock_dashboard TO stock_user;

# Exit psql
\q
```

**What just happened?** You created a database called `stock_dashboard` and a user to access it.

#### 2.2 Load Database Schema (Create Tables)
```bash
# From the project root folder (StockMarketTrader)
psql -d stock_dashboard -f database/schema.sql
```

**What this does**: Creates all 11 tables in your database:
- `users` (for login)
- `stocks` (stock information)
- `price_history` (daily prices)
- `fundamentals` (company financials)
- `technical_indicators` (RSI, MACD, etc.)
- `recommendations` (AI picks)
- `portfolio` (your holdings)
- `transactions` (buy/sell history)
- `watchlist` (stocks you're tracking)
- `investment_plans` (AI investment plans)
- `price_alerts` (price notifications)

**Expected output**: You should see `CREATE TABLE` messages for each table.

#### 2.3 Load Sample Data (Optional but Recommended)
```bash
# This loads 20 Nifty stocks and a demo portfolio
cd database
python3 seed_data.py
cd ..
```

**What this does**: Loads sample data so you can see the app in action immediately.

**Demo Login Credentials** (created by seed script):
- Email: `demo@example.com`
- Password: `demo123`

---

### **Step 3: Set Up the Backend (API Server)**

**What we're doing**: Setting up the Python server that handles all the logic (AI analysis, database queries, etc.)

#### 3.1 Install Python Dependencies
```bash
cd backend

# Create a virtual environment (isolated Python environment)
python3 -m venv venv

# Activate it
# On Mac/Linux:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# You should see (venv) at the start of your terminal prompt

# Install all required packages (this takes 2-3 minutes)
pip install -r requirements.txt
```

**What just happened?** You installed all the Python libraries the backend needs (FastAPI, SQLAlchemy, Google AI SDK, etc.)

#### 3.2 Configure Environment Variables

**What are environment variables?** Secret keys and configuration that the app needs to work.

```bash
# Copy the example file
cp .env.example .env

# Edit .env file with your details
# On Mac/Linux:
nano .env
# On Windows:
notepad .env
# Or use VS Code: code .env
```

**Replace the placeholder values with your actual keys** (from Step 5 of Prerequisites):

```bash
# Database Connection
DATABASE_URL=postgresql://stock_user:your_password_here@localhost:5432/stock_dashboard
# ☝️ Replace 'your_password_here' with the password you set in Step 2.1

# Google AI (for stock analysis)
GOOGLE_API_KEY=your_google_api_key_here
# ☝️ Paste your Google AI API key here

# Alpha Vantage (for stock fundamentals)
ALPHA_VANTAGE_API_KEY=your_alpha_vantage_key_here
# ☝️ Paste your Alpha Vantage API key here

# NewsAPI (for news headlines)
NEWS_API_KEY=your_newsapi_key_here
# ☝️ Paste your NewsAPI key here

# MCP Server URLs (these will run locally - don't change these)
MARKET_DATA_MCP_URL=http://localhost:8001
BROKER_MCP_URL=http://localhost:8002
NEWS_MCP_URL=http://localhost:8003
NOTIFY_MCP_URL=http://localhost:8004

# Telegram (optional - only if you want price alerts)
TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here
TELEGRAM_CHAT_ID=your_telegram_chat_id_here

# Security (generate a random string for SECRET_KEY)
SECRET_KEY=your_secret_key_here_use_random_string_like_abc123xyz789
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

**Save the file** (Ctrl+O then Enter in nano, or just Ctrl+S in other editors)

---

### **Step 4: Set Up MCP Servers (Data Fetchers)**

**What are MCP servers?** These are 4 separate mini-programs that fetch different types of data:
1. **market-data-mcp** - Gets stock prices and fundamentals
2. **news-mcp** - Gets news headlines and sentiment
3. **broker-mcp** - Manages your portfolio data
4. **notify-mcp** - Sends alerts (Telegram/email)

**Important**: You'll need to run each in a **separate terminal window** and keep them running.

---

#### 4.1 Market Data Server (Terminal 1)
```bash
# Open a NEW terminal window
cd mcp-servers/market-data-mcp

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env

# Edit .env and add your ALPHA_VANTAGE_API_KEY
# On Mac/Linux:
nano .env
# On Windows:
notepad .env

# Add this line:
ALPHA_VANTAGE_API_KEY=your_alpha_vantage_key_here

# Save and run the server
python server.py
```

**Expected output**: 
```
Market Data MCP Server running on http://localhost:8001
```

**Leave this terminal running!** Don't close it.

#### 4.2 News Server (Terminal 2)
```bash
# Open ANOTHER new terminal window
cd mcp-servers/news-mcp

python3 -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt

cp .env.example .env

# Edit .env and add NEWS_API_KEY and GOOGLE_API_KEY
# On Mac/Linux:
nano .env
# On Windows:
notepad .env

# Add these lines:
NEWS_API_KEY=your_newsapi_key_here
GOOGLE_API_KEY=your_google_api_key_here

# Save and run the server
python server.py
```

**Expected output**: 
```
News MCP Server running on http://localhost:8003
```

**Leave this terminal running too!**

#### 4.3 Notify Server (Terminal 3)
```bash
# Open ANOTHER new terminal window
cd mcp-servers/notify-mcp

python3 -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt

cp .env.example .env

# Edit .env (optional - only if you want Telegram alerts)
# On Mac/Linux:
nano .env
# On Windows:
notepad .env

# Add these lines (optional):
TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here
TELEGRAM_CHAT_ID=your_telegram_chat_id_here

# Save and run the server
python server.py
```

**Expected output**: 
```
Notify MCP Server running on http://localhost:8004
```

**Leave this terminal running!**

#### 4.4 Broker Server (Terminal 4)
```bash
# Open ANOTHER new terminal window
cd mcp-servers/broker-mcp

python3 -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt

# No .env file needed for this one

# Run the server
python server.py
```

**Expected output**: 
```
Broker MCP Server running on http://localhost:8002
SQLite database initialized at ./broker_data.db
```

**What this does**: Creates a local SQLite database to store your Groww portfolio data (uploaded via CSV/JSON).

**Leave this terminal running!**

---

**Checkpoint**: You should now have **4 terminal windows running** with these servers:
- Terminal 1: Market Data Server (port 8001)
- Terminal 2: News Server (port 8003)
- Terminal 3: Notify Server (port 8004)
- Terminal 4: Broker Server (port 8002)

---

### **Step 5: Run the Backend (API Server)**

**What we're doing**: Starting the main API server that connects everything together.

```bash
# Open ANOTHER new terminal window (Terminal 5)
cd backend

# Activate virtual environment if not already
source venv/bin/activate  # or venv\Scripts\activate on Windows

# Run the server
python main.py
```

**Expected output**:
```
Starting up...
Scheduler started
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
```

**Test it**: Open your browser and go to:
- **Main API**: [http://localhost:8000](http://localhost:8000)
  - You should see: `{"message": "Stock Investment Dashboard API"}`
- **API Documentation**: [http://localhost:8000/docs](http://localhost:8000/docs)
  - You should see an interactive API documentation page (Swagger UI)

**Leave this terminal running!**

---

**Checkpoint**: You should now have **5 terminal windows running**:
1. Market Data Server (port 8001)
2. News Server (port 8003)
3. Notify Server (port 8004)
4. Broker Server (port 8002)
5. Backend API Server (port 8000)

---

### **Step 6: Set Up the Frontend (Web Interface)**

**What we're doing**: Starting the Next.js web application (the interface you'll use in your browser).

```bash
# Open ANOTHER new terminal window (Terminal 6)
cd frontend

# Install dependencies (this takes 2-3 minutes)
npm install

# Copy environment file
cp .env.example .env.local

# Edit .env.local
# On Mac/Linux:
nano .env.local
# On Windows:
notepad .env.local
# Or: code .env.local
```

**Add this to `.env.local`**:
```bash
NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1
```

**Save the file** and run the frontend:

```bash
npm run dev
```

**Expected output**:
```
- ready started server on 0.0.0.0:3000, url: http://localhost:3000
- event compiled client and server successfully
```

**Open in browser**: [http://localhost:3000](http://localhost:3000)

You should see the **Stock Investment Dashboard** with three lists:
- Long-Term Investment Picks
- Short-Term/Swing Trade Picks
- Stocks to Avoid

**Leave this terminal running!**

---

**🎉 CONGRATULATIONS!** You now have **6 terminal windows running**:
1. Market Data Server (port 8001)
2. News Server (port 8003)
3. Notify Server (port 8004)
4. Broker Server (port 8002)
5. Backend API Server (port 8000)
6. Frontend Web App (port 3000)

---

## 🎯 What Should Be Running (Checklist)

After setup, you should have **6 terminal windows** running:

- [ ] **Backend API** - `http://localhost:8000` (Terminal 5)
- [ ] **Frontend** - `http://localhost:3000` (Terminal 6)
- [ ] **Market Data MCP** - `http://localhost:8001` (Terminal 1)
- [ ] **Broker MCP** - `http://localhost:8002` (Terminal 4)
- [ ] **News MCP** - `http://localhost:8003` (Terminal 2)
- [ ] **Notify MCP** - `http://localhost:8004` (Terminal 3)

**Plus**: PostgreSQL database running in the background

---

## 🧪 Testing the Setup

### Test 1: Backend API
```bash
# In a new terminal (Terminal 7)
curl http://localhost:8000/health

# Expected: {"status":"healthy"}
```

If you see `{"status":"healthy"}`, the backend is working! ✅

### Test 2: MCP Servers
```bash
curl http://localhost:8001/health
# Expected: {"status":"healthy","service":"market-data-mcp"}

curl http://localhost:8002/health
# Expected: {"status":"healthy","service":"broker-mcp"}

curl http://localhost:8003/health
# Expected: {"status":"healthy","service":"news-mcp"}

curl http://localhost:8004/health
# Expected: {"status":"healthy","service":"notify-mcp"}
```

If all 4 return `{"status":"healthy"}`, all MCP servers are working! ✅

### Test 3: Frontend
Open [http://localhost:3000](http://localhost:3000) in your browser.

You should see:
- A navigation bar with "Dashboard", "Portfolio", "Watchlist", etc.
- Three sections: "Long-Term Investment Picks", "Short-Term/Swing Trade Picks", "Stocks to Avoid"
- If you ran the seed script, you should see stock recommendations

If you see the dashboard, the frontend is working! ✅

### Test 4: Login
1. Go to [http://localhost:3000](http://localhost:3000)
2. Click "Login" (if you're not already logged in)
3. Use demo credentials:
   - Email: `demo@example.com`
   - Password: `demo123`
4. You should be redirected to the dashboard

If you can log in, authentication is working! ✅

### Test 5: API Documentation
Open [http://localhost:8000/docs](http://localhost:8000/docs)

You should see an interactive API documentation page (Swagger UI) with all 30+ endpoints.

If you see the API docs, everything is working! ✅

---

## ⚠️ Common Issues & Solutions

### Issue 1: "Database connection failed"
**Symptoms**: Backend crashes with `sqlalchemy.exc.OperationalError`

**Solutions**:
1. Make sure PostgreSQL is running:
   - **Mac**: `brew services start postgresql@14`
   - **Linux**: `sudo systemctl start postgresql`
   - **Windows**: Check Services app, start "PostgreSQL"

2. Check DATABASE_URL in `backend/.env` is correct:
   ```bash
   DATABASE_URL=postgresql://stock_user:your_password@localhost:5432/stock_dashboard
   ```

3. Test connection manually:
   ```bash
   psql -d stock_dashboard
   # If this fails, the database doesn't exist or PostgreSQL isn't running
   ```

---

### Issue 2: "Port already in use"
**Symptoms**: `Error: Address already in use` or `OSError: [Errno 48] Address already in use`

**Solutions**:
1. Find and kill the process using the port:
   ```bash
   # On Mac/Linux:
   lsof -ti:8000 | xargs kill  # Replace 8000 with your port
   
   # On Windows:
   netstat -ano | findstr :8000
   taskkill /PID <PID> /F
   ```

2. Or change the port:
   - Backend: Edit `backend/main.py`, change `port=8000` to `port=8001`
   - Frontend: Edit `frontend/.env.local`, change `NEXT_PUBLIC_API_URL`

---

### Issue 3: "Module not found" errors
**Symptoms**: `ModuleNotFoundError: No module named 'fastapi'` or similar

**Solutions**:
1. Make sure virtual environment is activated:
   ```bash
   # You should see (venv) at the start of your terminal prompt
   source venv/bin/activate  # Mac/Linux
   venv\Scripts\activate  # Windows
   ```

2. Reinstall dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. If still failing, delete `venv` folder and recreate:
   ```bash
   rm -rf venv
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

---

### Issue 4: Frontend shows "Failed to fetch" or "Network Error"
**Symptoms**: Dashboard shows loading spinner forever or error messages

**Solutions**:
1. Make sure backend is running on port 8000:
   ```bash
   curl http://localhost:8000/health
   # Should return: {"status":"healthy"}
   ```

2. Check `frontend/.env.local`:
   ```bash
   NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1
   # Make sure it ends with /api/v1
   ```

3. Check browser console (F12 → Console tab) for CORS errors

4. Make sure all 4 MCP servers are running

---

### Issue 5: "No stocks showing up" or "Empty dashboard"
**Symptoms**: Dashboard loads but shows no recommendations

**Solutions**:
1. Load seed data:
   ```bash
   cd database
   python3 seed_data.py
   ```

2. Generate recommendations manually:
   - Go to [http://localhost:8000/docs](http://localhost:8000/docs)
   - Find `POST /api/v1/recommendations/generate`
   - Click "Try it out" → "Execute"

3. Check if stocks exist in database:
   ```bash
   psql -d stock_dashboard
   SELECT COUNT(*) FROM stocks;
   # Should return > 0
   ```

---

### Issue 6: "API key invalid" or "Rate limit exceeded"
**Symptoms**: News or stock data not loading

**Solutions**:
1. Check your API keys in `backend/.env` and MCP server `.env` files

2. Verify API keys are valid:
   - Google AI: [https://makersuite.google.com/app/apikey](https://makersuite.google.com/app/apikey)
   - Alpha Vantage: [https://www.alphavantage.co/support/#api-key](https://www.alphavantage.co/support/#api-key)
   - NewsAPI: [https://newsapi.org/account](https://newsapi.org/account)

3. Check rate limits:
   - Alpha Vantage: 5 requests/min (free tier)
   - NewsAPI: 100 requests/day (free tier)
   - Wait a few minutes and try again

---

### Issue 7: "npm install" fails
**Symptoms**: `npm ERR!` messages during `npm install`

**Solutions**:
1. Make sure you have Node.js 18 or higher:
   ```bash
   node --version
   # Should be v18.x.x or higher
   ```

2. Clear npm cache:
   ```bash
   npm cache clean --force
   npm install
   ```

3. Delete `node_modules` and `package-lock.json`:
   ```bash
   rm -rf node_modules package-lock.json
   npm install
   ```

---

### Issue 8: "Login fails" or "Invalid credentials"
**Symptoms**: Can't log in with demo credentials

**Solutions**:
1. Make sure seed data was loaded:
   ```bash
   cd database
   python3 seed_data.py
   ```

2. Check if demo user exists:
   ```bash
   psql -d stock_dashboard
   SELECT email FROM users WHERE email = 'demo@example.com';
   # Should return: demo@example.com
   ```

3. Register a new user:
   - Go to [http://localhost:3000](http://localhost:3000)
   - Click "Register"
   - Create a new account

---

## 📊 Current Limitations & Important Notes

### ⚠️ Free API Tier Limits
1. **Alpha Vantage**: 5 requests/min, 500 requests/day
   - If you hit the limit, wait 1 minute before trying again
   - Consider upgrading to premium if you need more

2. **NewsAPI**: 100 requests/day
   - News might not load if you exceed the limit
   - Resets at midnight UTC

3. **Google AI (Gemini)**: 60 requests/minute
   - Should be sufficient for normal usage

### 📝 Known Limitations
1. **No real-time data**: Prices update when you refresh or when scheduler runs
2. **Scheduler runs daily**: Not real-time (3:30 PM IST for prices, 6:00 AM IST for recommendations)
3. **Sample data**: Seed script loads only 20 Nifty stocks (not full Nifty 500)
4. **No Groww API**: Manual CSV/JSON upload only (Groww doesn't provide public API)
5. **Local only**: Not deployed to cloud (runs on your computer)
6. **No mobile app**: Web app only (but mobile-responsive)

### 🔒 Security Notes
1. **Demo credentials are public**: Don't use `demo@example.com` for real trading
2. **Change SECRET_KEY**: Use a strong random string in production
3. **API keys in .env**: Never commit `.env` files to Git
4. **Local database**: No encryption (fine for local development)

### 💡 Performance Notes
1. **First load is slow**: AI analysis takes 5-10 seconds per stock
2. **Scheduler can be heavy**: Analyzing 50+ stocks takes 5-10 minutes
3. **Database grows**: Price history accumulates over time (clean up old data periodically)

---

## 🚀 How to Use the App (End-to-End Guide)

Now that everything is set up, here's how to actually use the app:

### 1️⃣ **First Time: Register & Login**

1. Open [http://localhost:3000](http://localhost:3000)
2. Click "Register" (top right)
3. Enter your details:
   - Full Name: `Your Name`
   - Email: `your.email@example.com`
   - Password: `your_password`
4. Click "Register"
5. You'll be redirected to login
6. Enter your email and password
7. Click "Login"

**OR** use demo credentials:
- Email: `demo@example.com`
- Password: `demo123`

---

### 2️⃣ **View AI Stock Recommendations**

1. After login, you'll see the **Dashboard**
2. Three lists are shown:
   - **Long-Term Investment Picks**: Stocks AI recommends for 3-5 year holding
   - **Short-Term/Swing Trade Picks**: Stocks for quick trades (days/weeks)
   - **Stocks to Avoid**: Stocks AI thinks are risky right now

3. Each stock shows:
   - **Score** (0-100): AI confidence level
   - **Current Price**: Latest price
   - **Day Change**: % change today
   - **AI Explanation**: Why the AI recommends/avoids this stock

4. Click any stock to see detailed analysis

---

### 3️⃣ **Analyze a Stock in Detail**

1. Click any stock from the dashboard
2. You'll see:
   - **Price Chart**: Interactive chart with 1M/6M/1Y/5Y timeframes
   - **Fundamentals**: PE ratio, PB ratio, ROE, debt/equity, revenue growth, promoter holding
   - **Technical Indicators**: RSI, MACD, 50-day MA, 200-day MA, support/resistance
   - **Recent News**: Headlines with sentiment tags (BULLISH/NEUTRAL/BEARISH)

3. Actions you can take:
   - **Buy**: Enter quantity and click "Buy" to add to portfolio
   - **Add to Watchlist**: Track without buying

---

### 4️⃣ **Import Your Groww Portfolio**

**Why?** To track your real holdings in the app.

1. **Export from Groww**:
   - Open Groww app/website
   - Go to Portfolio
   - Export holdings as CSV or JSON (if Groww provides this feature)
   - Save the file

2. **Upload to App**:
   - Go to [http://localhost:3000/portfolio](http://localhost:3000/portfolio)
   - Click "Import Groww Data"
   - Select "Holdings" or "Transactions"
   - Upload your CSV/JSON file
   - Click "Import"

3. **View Results**:
   - Your holdings will appear in the portfolio
   - Gain/loss will be calculated automatically

**Note**: If Groww doesn't provide export, you can:
- Download the CSV template from the app
- Manually fill in your holdings
- Upload the filled template

---

### 5️⃣ **Track Your Portfolio**

1. Go to [http://localhost:3000/portfolio](http://localhost:3000/portfolio)
2. You'll see:
   - **Holdings Table**: All your stocks with quantity, entry price, current price, P&L
   - **Total Portfolio Value**: Current total value
   - **Overall P&L**: Total profit/loss (₹ and %)
   - **Sector Allocation**: Pie chart showing diversification
   - **Stock Allocation**: Bar chart showing % of each stock
   - **Transaction History**: All buy/sell transactions

3. Actions:
   - **Buy More**: Click "Buy" on any stock
   - **Sell**: Click "Sell" and enter quantity
   - **Export**: Download portfolio as CSV

---

### 6️⃣ **Create a Watchlist**

1. Go to [http://localhost:3000/watchlist](http://localhost:3000/watchlist)
2. Click "Add Stock"
3. Search for a stock (e.g., "RELIANCE")
4. Click "Add to Watchlist"
5. Set price alerts (optional):
   - Click "Set Alert"
   - Choose "ABOVE" or "BELOW"
   - Enter target price
   - You'll get notified when price crosses the target

---

### 7️⃣ **Get AI Investment Plan**

**What it does**: AI suggests how to split your money across stocks based on your risk profile.

1. Go to [http://localhost:3000/planning](http://localhost:3000/planning)
2. Enter your details:
   - **Total Investable Capital**: ₹100,000 (example)
   - **Monthly SIP** (optional): ₹10,000
   - **Risk Profile**: Conservative / Balanced / Aggressive
3. Click "Generate Plan"
4. AI will suggest:
   - **Allocation**: % split between long-term, short-term, and cash
   - **Stock-wise amounts**: How much to invest in each stock
   - **Rationale**: Why each stock is recommended
   - **Expected returns**: Conservative/moderate/optimistic scenarios
   - **Diversification rules**: Max % per stock/sector

5. Review and decide:
   - AI follows safety rules (max 10% per stock, max 25% per sector)
   - You can adjust amounts manually
   - Click "Invest" to execute (adds to portfolio)

---

### 8️⃣ **Simulate "What If" Investments**

**What it does**: See projected outcomes if you invest ₹X in a stock today.

1. Go to [http://localhost:3000/simulator](http://localhost:3000/simulator)
2. Select a stock (e.g., "TCS")
3. Enter amount (e.g., ₹50,000)
4. Click "Simulate"
5. You'll see:
   - **Conservative scenario**: Worst-case return (e.g., +5% in 1 year)
   - **Moderate scenario**: Expected return (e.g., +15%)
   - **Optimistic scenario**: Best-case return (e.g., +30%)
   - **Risk metrics**: Volatility, historical avg return
   - **Visual chart**: Projected values

**Important**: This is an estimate based on historical data, NOT a guarantee.

---

### 9️⃣ **Check Recommendation History**

**Why?** To see if AI's past recommendations were accurate.

1. Go to [http://localhost:3000/recommendations](http://localhost:3000/recommendations)
2. You'll see:
   - **Historical recommendations table**: Date, stock, score, recommendation type, actual outcome
   - **Accuracy metrics**: Overall accuracy, long-term accuracy, short-term accuracy
   - **Performance charts**: Score vs actual return over time
   - **Accuracy by type**: Bar chart showing accuracy for each recommendation type

3. Filter by:
   - Date range
   - Stock symbol
   - Recommendation type (LONG_TERM / SHORT_TERM / AVOID)

---

### 🔟 **Daily Workflow**

**Morning (6:00 AM IST)**:
- Scheduler generates fresh AI recommendations
- Check dashboard for new picks

**During Market Hours (9:15 AM - 3:15 PM IST)**:
- Portfolio values update hourly
- Check watchlist for price alerts

**After Market Close (3:30 PM IST)**:
- Scheduler refreshes all stock data
- Fundamentals and technicals updated

**Your Actions**:
1. Review AI recommendations daily
2. Analyze stocks you're interested in
3. Update portfolio when you buy/sell
4. Check recommendation accuracy weekly
5. Regenerate investment plan monthly

---

### 🎯 **Quick Tips**

1. **Don't blindly follow AI**: Use recommendations as a starting point, do your own research
2. **Diversify**: Don't put all money in one stock (app enforces max 10% per stock)
3. **Check accuracy**: Review past recommendations to build confidence in AI
4. **Set alerts**: Use watchlist alerts to catch price movements
5. **Export data**: Regularly export portfolio for backup
6. **Update regularly**: Import Groww data weekly to keep portfolio in sync

---

### 📱 **Mobile Usage**

The app is mobile-responsive! Open [http://localhost:3000](http://localhost:3000) on your phone (if on same WiFi network):

1. Find your computer's IP address:
   ```bash
   # On Mac/Linux:
   ifconfig | grep inet
   # On Windows:
   ipconfig
   ```

2. On your phone, open browser and go to:
   ```
   http://<YOUR_IP>:3000
   # Example: http://192.168.1.100:3000
   ```

3. All features work on mobile!

---

## 📚 Useful Commands

### Stop Everything
```bash
# Press CTRL+C in each of the 6 terminal windows
# Or close all terminal windows
```

### Restart Backend
```bash
cd backend
source venv/bin/activate  # or venv\Scripts\activate on Windows
python main.py
```

### Restart Frontend
```bash
cd frontend
npm run dev
```

### Restart MCP Servers
```bash
# Market Data
cd mcp-servers/market-data-mcp
source venv/bin/activate
python server.py

# News
cd mcp-servers/news-mcp
source venv/bin/activate
python server.py

# Broker
cd mcp-servers/broker-mcp
source venv/bin/activate
python server.py

# Notify
cd mcp-servers/notify-mcp
source venv/bin/activate
python server.py
```

### Check Database
```bash
psql -d stock_dashboard

# Inside psql:
\dt  # List all tables
SELECT * FROM stocks LIMIT 10;  # View first 10 stocks
SELECT * FROM users;  # View users
SELECT * FROM portfolio WHERE user_id = 1;  # View portfolio for user 1
SELECT * FROM recommendations ORDER BY created_at DESC LIMIT 10;  # Latest recommendations
\q  # Exit
```

### View Logs
- **Backend logs**: Check the terminal where `python main.py` is running
- **Frontend logs**: Check browser console (F12 → Console tab)
- **MCP server logs**: Check the terminal where each MCP server is running
- **Database logs**: 
  - Mac: `/usr/local/var/log/postgresql@14.log`
  - Linux: `/var/log/postgresql/postgresql-14-main.log`
  - Windows: `C:\Program Files\PostgreSQL\14\data\log`

### Clear Database (Start Fresh)
```bash
# WARNING: This deletes all data!
psql -d stock_dashboard
DROP SCHEMA public CASCADE;
CREATE SCHEMA public;
\q

# Reload schema
psql -d stock_dashboard -f database/schema.sql

# Reload seed data
cd database
python3 seed_data.py
```

### Update Dependencies
```bash
# Backend
cd backend
source venv/bin/activate
pip install --upgrade -r requirements.txt

# Frontend
cd frontend
npm update
```

### Generate New Recommendations Manually
```bash
# Option 1: Via API
curl -X POST http://localhost:8000/api/v1/recommendations/generate \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"

# Option 2: Via Swagger UI
# Open http://localhost:8000/docs
# Find POST /api/v1/recommendations/generate
# Click "Try it out" → "Execute"
```

---

## 🎓 Learning Resources

If you want to understand the code better or customize the app:

### Technologies Used:
- **FastAPI**: [https://fastapi.tiangolo.com/](https://fastapi.tiangolo.com/) - Backend framework
- **Next.js**: [https://nextjs.org/docs](https://nextjs.org/docs) - Frontend framework
- **PostgreSQL**: [https://www.postgresql.org/docs/](https://www.postgresql.org/docs/) - Database
- **SQLAlchemy**: [https://docs.sqlalchemy.org/](https://docs.sqlalchemy.org/) - Database ORM
- **Google AI (Gemini)**: [https://ai.google.dev/docs](https://ai.google.dev/docs) - AI analysis
- **Recharts**: [https://recharts.org/](https://recharts.org/) - Charts
- **Tailwind CSS**: [https://tailwindcss.com/docs](https://tailwindcss.com/docs) - Styling

### Project Documentation:
- **IMPLEMENTATION_PROGRESS.md**: Detailed implementation status
- **PROJECT_OVERVIEW.md**: High-level project overview
- **QUICK_START_GUIDE.md**: Quick reference guide

---

## 💡 Summary

### ✅ **What Works (100% Complete)**:
- ✅ Backend API with 30+ endpoints
- ✅ User authentication (register, login, logout)
- ✅ Database with 11 tables
- ✅ All 4 MCP servers (market data, news, broker, notify)
- ✅ AI stock analysis and scoring
- ✅ Investment planning with risk profiles
- ✅ Frontend with 7 pages (dashboard, stock detail, portfolio, watchlist, recommendations, planning, simulator)
- ✅ Manual Groww data import (CSV/JSON)
- ✅ Scheduler for daily data refresh
- ✅ Price charts and visualizations
- ✅ Seed data with 20 Nifty stocks

### 🟡 **What's Optional (Nice-to-Have)**:
- 🟡 Unit tests and integration tests
- 🟡 Docker containerization
- 🟡 Cloud deployment
- 🟡 Database migrations (Alembic)
- 🟡 Advanced charts (TradingView)
- 🟡 WebSocket real-time updates
- 🟡 Mobile app (web is mobile-responsive)

### 📊 **Setup Requirements**:
- **Terminals needed**: 6 (backend + frontend + 4 MCP servers)
- **Prerequisites**: Python 3.10+, Node.js 18+, PostgreSQL 14+
- **API keys**: Google AI, Alpha Vantage, NewsAPI (all free)
- **Time to set up**: 30-45 minutes (first time)
- **Disk space**: ~500 MB (dependencies + database)

### 🎯 **Ready for**:
- ✅ **Local development**: Yes
- ✅ **Personal use**: Yes
- ✅ **Learning/experimentation**: Yes
- ❌ **Production deployment**: No (needs security hardening, testing, monitoring)
- ❌ **Real trading**: No (for educational purposes only)

---

## ❓ FAQ

### Q: Can I use this for real trading?
**A**: This is an educational project. Always do your own research and consult a financial advisor before investing.

### Q: Do I need to keep all 6 terminals running?
**A**: Yes, all 6 are needed for full functionality. You can skip MCP servers you don't need (e.g., notify-mcp if you don't want alerts).

### Q: Can I add more stocks beyond Nifty 50?
**A**: Yes! Edit `database/seed_data.py` to add more stocks, or manually insert into the `stocks` table.

### Q: How do I deploy this to the cloud?
**A**: You'll need to:
1. Set up a cloud database (AWS RDS, Google Cloud SQL, etc.)
2. Deploy backend to a server (AWS EC2, Google Cloud Run, Heroku, etc.)
3. Deploy frontend to Vercel or Netlify
4. Set up environment variables on cloud platforms
5. Configure CORS and security settings

### Q: Can I customize the AI analysis?
**A**: Yes! Edit `backend/app/services/ai_analyzer.py` to change the AI prompts and scoring logic.

### Q: How accurate are the AI recommendations?
**A**: AI accuracy depends on data quality and market conditions. Always check the recommendation history page to see past accuracy.

### Q: Can I use a different database?
**A**: Yes, SQLAlchemy supports MySQL, SQLite, etc. Change `DATABASE_URL` in `.env` and install the appropriate driver.

### Q: Do I need to run the scheduler?
**A**: The scheduler runs automatically when you start the backend. It refreshes data daily. You can disable it in `backend/main.py`.

### Q: How do I backup my data?
**A**: 
```bash
# Backup database
pg_dump stock_dashboard > backup.sql

# Restore database
psql -d stock_dashboard < backup.sql
```

---

## 📞 Support

**Issues?** Check:
1. **Common Issues & Solutions** section above
2. **IMPLEMENTATION_PROGRESS.md** for implementation details
3. **Backend logs** in terminal
4. **Browser console** (F12 → Console tab)
5. **API docs** at [http://localhost:8000/docs](http://localhost:8000/docs)

---

**🎉 You're all set! Happy investing! 📈**