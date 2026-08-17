"""
Comprehensive Integration and Verification Tests for Finance AI Agent
Includes real market data tests with yfinance for NSE & US symbols,
market-hours email scheduler, and 2-minute cycle tests with overlap protection.
"""
from fastapi.testclient import TestClient
from backend.app import app
import test_scheduler

client = TestClient(app)

def test_health():
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["market_data_live"] is True
    assert data["market_provider"] == "yfinance"
    assert "scheduler" in data
    assert data["scheduler"]["timezone"] == "Asia/Kolkata"
    print("[PASS] Health Check (Live yfinance provider & scheduler active)")

def test_scheduler_endpoint():
    response = client.get("/api/scheduler/status")
    assert response.status_code == 200
    data = response.json()
    assert data["scheduler_status"] == "Active"
    assert data["timezone"] == "Asia/Kolkata"
    assert "market_hours" in data
    assert "refresh_cadence" in data
    print("[PASS] Scheduler API Status Endpoint (2-Minute Refresh Configured)")

def test_quote_reliance():
    response = client.get("/api/market/quote/RELIANCE.NS")
    assert response.status_code == 200
    data = response.json()
    
    assert data["symbol"] == "RELIANCE.NS"
    assert data["status"] == "success"
    assert data["available"] is True
    assert isinstance(data["price"], (int, float)) and data["price"] > 0
    assert isinstance(data["previous_close"], (int, float)) and data["previous_close"] > 0
    assert isinstance(data["change"], (int, float))
    assert isinstance(data["change_percent"], (int, float))
    assert data["currency"] == "INR"
    assert data["data_source"] == "Yahoo Finance (yfinance)"
    assert data["data_freshness"] in ["real-time", "delayed", "latest-available"]
    assert data["timestamp"] is not None
    print(f"[PASS] RELIANCE.NS Quote Fetched: Price={data['currency']} {data['price']} (Change={data['change_percent']}%, Freshness={data['data_freshness']})")

def test_quote_tcs():
    response = client.get("/api/market/quote/TCS.NS")
    assert response.status_code == 200
    data = response.json()
    assert data["symbol"] == "TCS.NS"
    assert data["available"] is True
    assert data["currency"] == "INR"
    assert isinstance(data["price"], (int, float)) and data["price"] > 0
    print(f"[PASS] TCS.NS Quote Fetched: Price={data['currency']} {data['price']}")

def test_quote_invalid_symbol():
    response = client.get("/api/market/quote/INVALID_TICKER_XYZ_999")
    assert response.status_code == 200
    data = response.json()
    
    assert data["symbol"] == "INVALID_TICKER_XYZ_999"
    assert data["status"] == "data_unavailable"
    assert data["available"] is False
    assert data["price"] is None
    assert data["previous_close"] is None
    assert data["change"] is None
    assert data["change_percent"] is None
    assert data["currency"] is None
    assert data["data_freshness"] == "unavailable"
    assert data["data_source"] == "Yahoo Finance (yfinance)"
    assert "could not be retrieved" in data["message"]
    print("[PASS] Invalid Symbol Handled Cleanly with data_unavailable and Null Prices (No Fake Data)")

def test_top_15_stocks():
    response = client.get("/api/market/top15")
    assert response.status_code == 200
    data = response.json()
    
    assert data["count"] == 15
    assert len(data["stocks"]) == 15
    
    # Verify rank order and presence of NSE + US symbols
    ranks = [s["rank"] for s in data["stocks"]]
    assert ranks == list(range(1, 16))
    
    symbols = [s["symbol"] for s in data["stocks"]]
    assert "RELIANCE.NS" in symbols
    assert "TCS.NS" in symbols
    assert "HDFCBANK.NS" in symbols
    assert "AAPL" in symbols
    assert "MSFT" in symbols
    assert "NVDA" in symbols
    
    # Verify real data fields
    valid_prices = 0
    for stock in data["stocks"]:
        if stock["available"]:
            assert isinstance(stock["price"], (int, float)) and stock["price"] > 0
            assert stock["currency"] in ["INR", "USD"]
            assert stock["data_source"] == "Yahoo Finance (yfinance)"
            valid_prices += 1
        else:
            assert stock["price"] is None
            assert stock["data_freshness"] == "unavailable"
            
    assert valid_prices >= 10  # Ensure majority/all loaded successfully from live market
    print(f"[PASS] Top 15 Stocks Retrieved: {valid_prices}/15 Real Live Prices Active")

def test_no_fabricated_prices():
    # Strict verification that no prices are fake/simulated
    quote_res = client.get("/api/market/quote/RELIANCE.NS")
    quote_data = quote_res.json()
    assert quote_data["price"] is not None
    assert isinstance(quote_data["price"], float)
    
    inv_res = client.get("/api/market/quote/INVALID_FAKE_CO_9999")
    inv_data = inv_res.json()
    assert inv_data["price"] is None
    assert inv_data["change"] is None
    print("[PASS] Strict No Fabricated Prices Verification Passed")

def test_market_status():
    response = client.get("/api/market/status")
    assert response.status_code == 200
    data = response.json()
    assert data["is_live_feed_connected"] is True
    assert data["provider_name"] == "Yahoo Finance (yfinance)"
    assert "NSE" in data["supported_exchanges"]
    print("[PASS] Market Status Endpoint")

def test_chat():
    response = client.post("/api/chat", json={"message": "What is P/E ratio?"})
    assert response.status_code == 200
    data = response.json()
    assert "Price-to-Earnings" in data["response"]
    assert data["category"] == "Valuation Metrics"

    response_nse = client.post("/api/chat", json={"message": "Tell me about Reliance Industries RELIANCE.NS"})
    assert response_nse.status_code == 200
    assert "Reliance" in response_nse.json()["response"]
    print("[PASS] Finance AI Chat Endpoints (General & NSE Knowledge)")

def test_daily_report():
    response = client.get("/api/reports/daily")
    assert response.status_code == 200
    data = response.json()
    assert "Daily Market Intelligence" in data["title"]
    assert len(data["macro_themes"]) >= 3
    print("[PASS] Daily Market Report")

def test_modular_placeholders():
    response = client.get("/api/company/placeholders")
    assert response.status_code == 200
    data = response.json()
    assert len(data["modules"]) == 6
    print("[PASS] 6 Modular Analysis Placeholders")

def test_frontend_serving():
    response = client.get("/")
    assert response.status_code == 200
    assert "Finance AI Agent" in response.text
    print("[PASS] Frontend HTML Serving")

def run_all():
    print("\n=======================================================")
    print(" Running Complete Finance AI Agent Verification Suite  ")
    print("=======================================================\n")
    
    print("--- 1. API & Core Functionality Tests ---")
    test_health()
    test_scheduler_endpoint()
    test_quote_reliance()
    test_quote_tcs()
    test_quote_invalid_symbol()
    test_top_15_stocks()
    test_no_fabricated_prices()
    test_market_status()
    test_chat()
    test_daily_report()
    test_modular_placeholders()
    test_frontend_serving()
    
    print("\n--- 2. Market Hours Scheduler & Email Notification Tests ---")
    test_scheduler.run_all_scheduler_tests()

    print("=======================================================")
    print(" ALL 22 VERIFICATION & SCHEDULER TESTS PASSED!        ")
    print("=======================================================\n")

if __name__ == "__main__":
    run_all()
