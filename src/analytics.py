"""Department cost KPI and operational risk analytics using SQLite."""
from __future__ import annotations

import csv
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "department_performance.csv"
OUT = ROOT / "outputs"


def load_data(path: Path = DATA) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def risk_status(utilization: float) -> str:
    if utilization > 1:
        return "OVER_BUDGET"
    if utilization >= 0.90:
        return "NEAR_LIMIT"
    return "WITHIN_PLAN"


def build_database(rows: list[dict], db_path: Path) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    if db_path.exists():
        db_path.unlink()
    conn = sqlite3.connect(db_path)
    conn.execute("""
        CREATE TABLE department_monthly (
            department TEXT NOT NULL,
            month TEXT NOT NULL,
            budget REAL NOT NULL CHECK (budget >= 0),
            actual_spend REAL NOT NULL CHECK (actual_spend >= 0),
            units_processed INTEGER NOT NULL CHECK (units_processed >= 0),
            incidents INTEGER NOT NULL CHECK (incidents >= 0),
            PRIMARY KEY (department, month)
        )
    """)
    conn.executemany(
        "INSERT INTO department_monthly VALUES (?, ?, ?, ?, ?, ?)",
        [(r["department"], r["month"], float(r["budget"]), float(r["actual_spend"]),
          int(r["units_processed"]), int(r["incidents"])) for r in rows],
    )
    conn.execute("""
        CREATE VIEW department_kpis AS
        SELECT department, month, budget, actual_spend,
               ROUND(actual_spend - budget, 2) AS variance_dollars,
               ROUND(100.0 * actual_spend / NULLIF(budget, 0), 2) AS utilization_pct,
               units_processed, incidents,
               CASE
                 WHEN actual_spend > budget THEN 'OVER_BUDGET'
                 WHEN actual_spend >= budget * 0.90 THEN 'NEAR_LIMIT'
                 ELSE 'WITHIN_PLAN'
               END AS risk_status
        FROM department_monthly
    """)
    conn.commit()
    return conn


def export_query(conn: sqlite3.Connection, query: str, path: Path) -> int:
    cursor = conn.execute(query)
    rows = cursor.fetchall()
    columns = [d[0] for d in cursor.description]
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(columns)
        writer.writerows(rows)
    return len(rows)


def main() -> None:
    conn = build_database(load_data(), OUT / "operational_analytics.sqlite")
    count = export_query(conn, "SELECT * FROM department_kpis ORDER BY month, department",
                         OUT / "department_kpis.csv")
    flagged = export_query(conn, "SELECT * FROM department_kpis WHERE risk_status != 'WITHIN_PLAN' ORDER BY month, department",
                           OUT / "risk_review.csv")
    conn.close()
    print(f"Exported {count} department-month KPI rows; {flagged} flagged for review.")


if __name__ == "__main__":
    main()
