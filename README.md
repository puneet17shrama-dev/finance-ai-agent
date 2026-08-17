# 📊 Finance AI Agent

> A modern, modular web-based **Finance AI Agent** and financial analysis dashboard built with Python (FastAPI) and clean, responsive modern web UI.

---

## 🌟 What is this project?

The **Finance AI Agent** is an educational and analytical platform designed to make financial intelligence, fundamental analysis, and market data exploration intuitive and accessible.

This is **Version 1 (Basic Working Structure)**, architected specifically so beginners can understand each component and easily connect real-world market APIs in future steps.

---

## 🎯 Key Features Built in Version 1

1. **🤖 Finance AI Assistant (Chat Engine)**
   - Conversational financial reasoning engine.
   - Built-in knowledge of valuation metrics (**P/E, PEG, EV/EBITDA**), financial statements (**Balance Sheet, Income Statement, Cash Flow**), **DCF Modeling**, **Free Cash Flow**, **ROE vs ROIC**, and macroeconomic indicators.
   - Interactive prompt pills for 1-click questions.
   - Pluggable architecture ready for OpenAI, Gemini, or Anthropic LLMs.

2. **📊 Clean Financial Dashboard**
   - Overview of system health, active reasoning engine, and watchlist counters.
   - Quick navigation buttons to all financial analysis sub-tools.
   - Daily market briefing previews.

3. **📈 Top 15 Running Stocks Watchlist**
   - Tracks 15 mega-cap market leaders (AAPL, MSFT, NVDA, AMZN, GOOGL, META, BRK.B, TSLA, AVGO, JPM, LLY, UNH, V, XOM, MA).
   - Real-time search and sector filtering (Technology, Financials, Healthcare, Consumer, Energy).
   - **Zero Fake Live Prices:** In accordance with financial data integrity guidelines, all stock cards and tables display clear integration status rather than fabricated simulated prices.

4. **📑 Daily Market Intelligence Briefing**
   - Executive macro briefing framework.
   - Macroeconomic themes (Central Bank Policy, Corporate Earnings, Inflation & Labor).
   - Key economic calendar watchlist (FOMC rate decisions, CPI releases, GDP, Non-Farm Payrolls).
   - Sector rotation focus matrix and AI fundamental investment guidance.

5. **🧩 6 Modular Analysis Placeholders (API-Ready)**
   - **Live Market Data:** Prepared for REST & WebSocket live tick streaming (Polygon / Finnhub).
   - **Company Information:** Metadata profile schema for leadership, industry, and description.
   - **Financial Statements:** Annual/Quarterly 10-K and 10-Q parser slots (Income, Balance, Cash Flow).
   - **Financial Ratios:** Multiples catalog (Valuation, Profitability, Liquidity, Solvency).
   - **Company News Feed:** Headline ingestion and NLP sentiment tagging schema.
   - **Company Comparison Matrix:** Multi-ticker side-by-side benchmarking module.

---

## 🏗️ Project Directory Structure

```
Agent/
├── backend/
│   ├── __init__.py
│   ├── config.py                 # Environment settings & API key definitions
│   ├── services/
│   │   ├── __init__.py
│   │   ├── agent_service.py      # AI financial reasoning engine & knowledge base
│   │   ├── market_service.py     # Top 15 stocks provider & market status
│   │   ├── company_service.py    # 6 Modular analysis placeholder schemas
│   │   └── report_service.py     # Daily market briefing generator
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── chat.py               # /api/chat endpoints
│   │   ├── market.py             # /api/market endpoints
│   │   ├── company.py            # /api/company/placeholders endpoints
│   │   └── reports.py            # /api/reports/daily endpoints
│   └── app.py                    # Main FastAPI application & static server
├── frontend/
│   ├── index.html                # Single-page dashboard & chat interface
│   ├── css/
│   │   └── style.css             # Modern dark slate financial styling
│   └── js/
│       ├── api.js                # Centralized API fetch client
│       ├── chat.js               # Chat assistant controller & markdown parser
│       ├── market.js             # Stock watchlist and daily report controller
│       └── app.js                # Tab switching and app coordinator
├── requirements.txt              # Minimal Python dependencies
├── run.py                        # Single-command launcher
├── .env.example                  # Environment configuration template
└── README.md                     # Step-by-step documentation
```

---

## 🚀 How to Run Locally (Step-by-Step for Beginners)

### Step 1: Install Dependencies
Open your terminal in this directory and run:
```powershell
python -m pip install -r requirements.txt
```

### Step 2: Start the Application
Run the launcher script:
```powershell
python run.py
```

### Step 3: Open in Your Browser
- **Web Dashboard:** Open [http://127.0.0.1:8000](http://127.0.0.1:8000)
- **Interactive API Documentation:** Open [http://127.0.0.1:8000/api/docs](http://127.0.0.1:8000/api/docs)

---

## 🔑 Future Steps: Connecting Real Market APIs & LLMs

When you want to connect real live data feeds:

1. Copy `.env.example` to `.env`:
   ```powershell
   copy .env.example .env
   ```
2. Insert your free API keys for:
   - **Market Data:** Alpha Vantage, Finnhub, or Polygon.io.
   - **AI Brain (Optional):** OpenAI, Google Gemini, or Anthropic Claude.
3. The modular backend services in `backend/services/` are already structured to use these keys seamlessly!
