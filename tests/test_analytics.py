import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.analytics import build_database, risk_status


class AnalyticsTests(unittest.TestCase):
    def test_risk_thresholds(self):
        self.assertEqual(risk_status(1.01), "OVER_BUDGET")
        self.assertEqual(risk_status(0.95), "NEAR_LIMIT")
        self.assertEqual(risk_status(0.80), "WITHIN_PLAN")

    def test_sql_kpi_view(self):
        with tempfile.TemporaryDirectory() as temp:
            db = Path(temp) / "test.sqlite"
            rows = [{"department":"Operations","month":"2026-01","budget":"100",
                     "actual_spend":"110","units_processed":"10","incidents":"1"}]
            conn = build_database(rows, db)
            result = conn.execute("SELECT variance_dollars, utilization_pct, risk_status FROM department_kpis").fetchone()
            conn.close()
            self.assertEqual(result, (10.0, 110.0, "OVER_BUDGET"))


if __name__ == "__main__":
    unittest.main()
