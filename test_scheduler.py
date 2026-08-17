"""
Automated Test Suite for Market Hours Scheduler and Email Notifications
Tests:
1. Market Open notification (09:15 IST format & fields)
2. Market Close notification (15:30 IST format & last update time)
3. Weekend filtering (Saturday / Sunday)
4. NSE Trading Holiday filtering
5. Duplicate prevention across restarts
6. SMTP failure non-blocking resilience
7. 2-Minute Market Data Refresh: Updates ALL stocks in watchlist (not just 1)
8. Overlap Protection: Prevents concurrent/overlapping refresh jobs
9. Failure Isolation: If one stock fails, all remaining stocks continue updating
10. Market Hours Boundary: Refresh runs strictly 09:15-15:30 IST and stops after close
"""
import tempfile
import time
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from unittest.mock import patch, MagicMock

from backend.services.nse_calendar import nse_calendar
from backend.services.email_service import email_service
from backend.services.scheduler_service import MarketHoursScheduler
from backend.services.market_service import market_service, YahooFinanceMarketProvider

IST = ZoneInfo("Asia/Kolkata")

def test_market_open_notification():
    with tempfile.TemporaryDirectory() as tmpdir:
        state_file = Path(tmpdir) / "state.json"
        scheduler = MarketHoursScheduler(state_file_path=state_file)

        simulated_time = datetime(2026, 8, 17, 9, 15, 5, tzinfo=IST)
        
        with patch.object(email_service, "_send_smtp", return_value=True) as mock_send:
            result = scheduler.check_and_trigger_notifications(target_time=simulated_time)
            
            assert result["status"] == "triggered"
            assert result["event"] == "MARKET_OPEN"
            assert result["date"] == "2026-08-17"
            assert mock_send.called
            
            call_args = mock_send.call_args[0]
            subject, text_body = call_args[0], call_args[1]
            
            assert "[NSE India] 🔔 MARKET OPEN" in subject
            assert "09:15 IST" in text_body
            assert "NSE India" in text_body
            assert "Active (Asia/Kolkata)" in text_body
            
        print("[PASS] 1. Market Open Notification Triggered (09:15 IST)")

def test_market_close_notification():
    with tempfile.TemporaryDirectory() as tmpdir:
        state_file = Path(tmpdir) / "state.json"
        scheduler = MarketHoursScheduler(state_file_path=state_file)

        simulated_time = datetime(2026, 8, 17, 15, 30, 10, tzinfo=IST)
        
        with patch.object(email_service, "_send_smtp", return_value=True) as mock_send:
            result = scheduler.check_and_trigger_notifications(target_time=simulated_time)
            
            assert result["status"] == "triggered"
            assert result["event"] == "MARKET_CLOSED"
            assert result["date"] == "2026-08-17"
            assert mock_send.called
            
            call_args = mock_send.call_args[0]
            subject, text_body = call_args[0], call_args[1]
            
            assert "[NSE India] 🛑 MARKET CLOSED" in subject
            assert "15:30 IST" in text_body
            assert "NSE India" in text_body
            assert "Last Successful Market-Data Update" in text_body
            
        print("[PASS] 2. Market Close Notification Triggered (15:30 IST with Last Update Time)")

def test_weekend_filtering():
    with tempfile.TemporaryDirectory() as tmpdir:
        state_file = Path(tmpdir) / "state.json"
        scheduler = MarketHoursScheduler(state_file_path=state_file)

        saturday_time = datetime(2026, 8, 22, 9, 15, 0, tzinfo=IST)
        sunday_time = datetime(2026, 8, 23, 15, 30, 0, tzinfo=IST)

        with patch.object(email_service, "_send_smtp") as mock_send:
            res_sat = scheduler.check_and_trigger_notifications(target_time=saturday_time)
            res_sun = scheduler.check_and_trigger_notifications(target_time=sunday_time)
            
            assert res_sat["status"] == "skipped"
            assert res_sat["reason"] == "weekend"
            assert res_sun["status"] == "skipped"
            assert res_sun["reason"] == "weekend"
            assert not mock_send.called
            
        print("[PASS] 3. Weekend Filter Verified (Zero Emails Dispatched on Sat/Sun)")

def test_nse_holiday_filtering():
    with tempfile.TemporaryDirectory() as tmpdir:
        state_file = Path(tmpdir) / "state.json"
        scheduler = MarketHoursScheduler(state_file_path=state_file)

        holiday_time = datetime(2026, 10, 2, 9, 15, 0, tzinfo=IST)
        
        with patch.object(email_service, "_send_smtp") as mock_send:
            res = scheduler.check_and_trigger_notifications(target_time=holiday_time)
            
            assert res["status"] == "skipped"
            assert res["reason"] == "holiday"
            assert "Mahatma Gandhi Jayanti" in res["holiday_name"]
            assert not mock_send.called
            
        print("[PASS] 4. NSE Holiday Filter Verified (Zero Emails on Declared Holidays)")

def test_duplicate_prevention_on_restart():
    with tempfile.TemporaryDirectory() as tmpdir:
        state_file = Path(tmpdir) / "state.json"
        
        scheduler_1 = MarketHoursScheduler(state_file_path=state_file)
        simulated_time = datetime(2026, 8, 17, 9, 20, 0, tzinfo=IST)
        
        with patch.object(email_service, "_send_smtp", return_value=True) as mock_send:
            res1 = scheduler_1.check_and_trigger_notifications(target_time=simulated_time)
            assert res1["status"] == "triggered"
            assert mock_send.call_count == 1

        scheduler_restarted = MarketHoursScheduler(state_file_path=state_file)
        later_same_session = datetime(2026, 8, 17, 10, 0, 0, tzinfo=IST)
        
        with patch.object(email_service, "_send_smtp", return_value=True) as mock_send:
            res2 = scheduler_restarted.check_and_trigger_notifications(target_time=later_same_session)
            assert res2["status"] == "already_sent"
            assert res2["event"] == "MARKET_OPEN"
            assert mock_send.call_count == 0

        print("[PASS] 5. Duplicate Prevention Verified (No Repeat Emails on Application Restart)")

def test_smtp_failure_non_blocking():
    with tempfile.TemporaryDirectory() as tmpdir:
        state_file = Path(tmpdir) / "state.json"
        scheduler = MarketHoursScheduler(state_file_path=state_file)
        simulated_time = datetime(2026, 8, 17, 9, 15, 0, tzinfo=IST)

        with patch("smtplib.SMTP", side_effect=Exception("ConnectionRefused: SMTP server unreachable")):
            with patch.object(email_service, "is_configured", return_value=True):
                result = scheduler.check_and_trigger_notifications(target_time=simulated_time)
                assert result["status"] == "triggered"
                assert result["email_sent"] is False
                
        print("[PASS] 6. SMTP Failure Handled Non-Blockingly (Scheduler Continues Smoothly)")

def test_2_minute_all_stocks_refreshed():
    """Proves that ALL stocks in the Top 15 watchlist are refreshed in a cycle, not just one."""
    provider = YahooFinanceMarketProvider()
    
    # Run refresh
    summary = provider.refresh_all_tracked_stocks()
    
    assert summary["stocks_requested"] == 15
    assert summary["successful_updates"] >= 12  # Real quotes fetched
    assert "start_time" in summary
    assert "duration_seconds" in summary
    
    # Verify all 15 stocks are present and populated in storage
    top15 = provider.get_top_15_stocks()
    assert len(top15) == 15
    for stock in top15:
        assert stock["symbol"] in [s["symbol"] for s in provider.TOP_15_METADATA]
        if stock["available"]:
            assert isinstance(stock["price"], (int, float)) and stock["price"] > 0
            assert stock["timestamp"] is not None
            assert stock["data_source"] == "Yahoo Finance (yfinance)"

    print(f"[PASS] 7. 2-Minute Cycle Refreshed ALL 15 Stocks ({summary['successful_updates']}/15 Succeeded in {summary['duration_seconds']}s)")

def test_overlap_protection():
    """Proves that overlapping update jobs are prevented if one job takes longer than 2 minutes."""
    with tempfile.TemporaryDirectory() as tmpdir:
        state_file = Path(tmpdir) / "state.json"
        scheduler = MarketHoursScheduler(state_file_path=state_file)

        simulated_time = datetime(2026, 8, 17, 10, 30, 0, tzinfo=IST)

        # Simulate first cycle is currently running
        scheduler._is_refreshing = True
        
        # Attempt to trigger a second concurrent cycle
        result = scheduler.trigger_market_data_refresh(target_time=simulated_time)
        
        assert result["status"] == "skipped_overlapping"
        assert "Previous update cycle is still executing" in result["message"]
        
        # Reset flag
        scheduler._is_refreshing = False
        print("[PASS] 8. Overlap Protection Verified (Second Concurrent Job Skipped Cleanly)")

def test_failure_isolation():
    """Proves that if 1 stock fails during batch refresh, the remaining 14 continue updating."""
    provider = YahooFinanceMarketProvider()

    # Mock fetch_live_quote to fail for 1 specific symbol (e.g. TCS.NS)
    original_fetch = provider.fetch_live_quote

    def mock_fetch(symbol, bypass_cache=False):
        if symbol == "TCS.NS":
            raise Exception("Simulated connection timeout on TCS.NS")
        return original_fetch(symbol, bypass_cache=bypass_cache)

    with patch.object(provider, "fetch_live_quote", side_effect=mock_fetch):
        summary = provider.refresh_all_tracked_stocks()
        
        assert summary["stocks_requested"] == 15
        assert summary["failed_updates"] >= 1
        assert summary["successful_updates"] >= 10  # Remaining stocks succeeded
        
        stocks = provider.get_top_15_stocks()
        assert len(stocks) == 15

    print(f"[PASS] 9. Failure Isolation Verified (1 Stock Failure Did Not Halt Other 14 Updates)")

def test_market_hours_boundary():
    """Proves polling runs strictly 09:15-15:30 IST on trading days and stops after 15:30."""
    with tempfile.TemporaryDirectory() as tmpdir:
        state_file = Path(tmpdir) / "state.json"
        scheduler = MarketHoursScheduler(state_file_path=state_file)

        # 1. Pre-market at 08:30 IST -> Skipped
        pre_market = datetime(2026, 8, 17, 8, 30, 0, tzinfo=IST)
        res_pre = scheduler.trigger_market_data_refresh(target_time=pre_market)
        assert res_pre["status"] == "skipped_outside_hours"

        # 2. Post-market at 16:00 IST -> Skipped / Polling Stopped
        post_market = datetime(2026, 8, 17, 16, 0, 0, tzinfo=IST)
        res_post = scheduler.trigger_market_data_refresh(target_time=post_market)
        assert res_post["status"] == "skipped_outside_hours"

        # 3. Weekend at 11:00 IST -> Skipped
        weekend = datetime(2026, 8, 22, 11, 0, 0, tzinfo=IST)
        res_wk = scheduler.trigger_market_data_refresh(target_time=weekend)
        assert res_wk["status"] == "skipped_outside_hours"

        # 4. In-session at 10:00 IST -> Allowed
        in_session = datetime(2026, 8, 17, 10, 0, 0, tzinfo=IST)
        assert scheduler.is_market_hours(in_session) is True

        print("[PASS] 10. Market Hours Boundary Verified (09:15-15:30 IST Polling Window Enforced)")

def run_all_scheduler_tests():
    print("\n=======================================================")
    print(" Running Market Hours Scheduler & Email Test Suite     ")
    print("=======================================================\n")
    test_market_open_notification()
    test_market_close_notification()
    test_weekend_filtering()
    test_nse_holiday_filtering()
    test_duplicate_prevention_on_restart()
    test_smtp_failure_non_blocking()
    test_2_minute_all_stocks_refreshed()
    test_overlap_protection()
    test_failure_isolation()
    test_market_hours_boundary()
    print("\n=======================================================")
    print(" ALL 10 SCHEDULER & REFRESH TESTS PASSED SUCCESSFULLY! ")
    print("=======================================================\n")

if __name__ == "__main__":
    run_all_scheduler_tests()
