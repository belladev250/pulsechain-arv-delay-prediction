"""Unit tests for the stock-depletion forecast (a pure function: no database or model needed)."""
import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))
from services.stock import delay_figures, forecast_stock  # noqa: E402

TODAY = date(2026, 12, 1)


def run(stock, monthly, delivery=None, p_late=0.2, mean_delay=15, p75_delay=20):
    return forecast_stock(stock, monthly, delivery, p_late, mean_delay, p75_delay, TODAY)


class DaysOfStockTests(unittest.TestCase):
    def test_days_of_stock_uses_average_daily_use(self):
        out = run(304, 304)  # 304 units used per month = 10 a day
        self.assertEqual(out["days_of_stock"], 30.4)
        self.assertEqual(out["stockout_date"], "2026-12-31")

    def test_no_consumption_gives_no_run_out_date(self):
        out = run(100, 0)
        self.assertIsNone(out["days_of_stock"])
        self.assertEqual(out["status"], "ok")


class StatusTests(unittest.TestCase):
    def test_stock_out_before_scheduled_delivery(self):
        out = run(100, 304, date(2026, 12, 20))  # lasts 10 days, delivery in 19
        self.assertEqual(out["status"], "stockout_expected")
        self.assertGreater(out["gap_days"], 0)

    def test_delay_risk_can_turn_on_time_into_a_gap(self):
        # Stock lasts 21 days, delivery scheduled in 19, but the expected delay pushes arrival past day 21.
        out = run(210, 304, date(2026, 12, 20), p_late=0.5, mean_delay=10)
        self.assertEqual(out["status"], "stockout_expected")

    def test_at_risk_when_only_a_late_delivery_would_cause_a_gap(self):
        out = run(250, 304, date(2026, 12, 20), p_late=0.1, mean_delay=10, p75_delay=20)
        self.assertEqual(out["status"], "at_risk")

    def test_ok_when_stock_outlasts_even_a_late_delivery(self):
        out = run(1000, 304, date(2026, 12, 20))
        self.assertEqual(out["status"], "ok")
        self.assertEqual(out["gap_days"], 0)

    def test_no_delivery_scheduled_and_under_a_month_of_stock_is_a_stock_out(self):
        self.assertEqual(run(200, 304)["status"], "stockout_expected")

    def test_no_delivery_scheduled_and_under_two_months_is_at_risk(self):
        self.assertEqual(run(450, 304)["status"], "at_risk")

    def test_no_delivery_scheduled_but_plenty_of_stock_is_ok(self):
        self.assertEqual(run(3000, 304)["status"], "ok")


class DelayFigureTests(unittest.TestCase):
    def test_unknown_country_uses_overall_figures(self):
        mean_delay, p75_delay = delay_figures("Atlantis")
        self.assertGreater(mean_delay, 0)
        self.assertGreaterEqual(p75_delay, 0)


if __name__ == "__main__":
    unittest.main()
