# Operational Risk & Performance Analytics

A SQL and Python analytics project that summarizes synthetic departmental spending, measures budget performance, and flags operating areas for management review.

## Features
- Loads synthetic department-level monthly data into SQLite.
- Builds SQL views for spending variance, utilization, and risk categories.
- Exports KPI and risk-review tables to CSV for use in Excel, Tableau, or Power BI.
- Includes automated tests for KPI and risk logic.

## Run
```bash
python -m src.analytics
python -m unittest discover -s tests -v
```

Generated database and reports are stored in `outputs/`. The data is synthetic and the risk thresholds are illustrative; they are not a substitute for an organization's approved risk framework.

## Risk methodology
Budget utilization is actual spend divided by approved budget. Utilization above 100% is flagged as OVER_BUDGET; utilization from 90% through 100% is flagged as NEAR_LIMIT; lower utilization is WITHIN_PLAN.
