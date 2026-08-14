# chinook-de-pipeline

A Python-based data engineering pipeline for the **Chinook SQLite** sample database. It performs schema discovery, data quality checks, query execution, summary table management, pivot generation, and visualization, all orchestrated from a single entry point.

---

## Overview

This project automates analytics over the classic Chinook music store database. It runs SQL queries (standard, parameterized, and pivot-based), validates data health, builds a `SalesSummary` mart, and produces CSV outputs plus a monthly revenue chart.

---

## Features

| Feature | Description |
|---|---|
| **Schema Discovery** | Introspects the SQLite database and writes `schema.json` with tables, columns, foreign keys, and indexes. |
| **Data Quality Report** | Generates `db-quality-report.json` flagging null percentages and columns with >50% nulls. |
| **DB Health Check** | Runs `PRAGMA integrity_check` before every pipeline run. |
| **Query Execution** | Executes `.sql` files from `queries/` and writes results to `query-results/` as CSV. |
| **Parameterized Queries** | Supports parameterized SQL (e.g., year and limit placeholders). |
| **Pivot Queries** | Reads `.json` pivot declarations and uses pandas to produce monthly/yearly pivoted CSVs. |
| **Sales Summary** | Builds/updates a `SalesSummary` table (month × country granularity) and validates it against source invoices. |
| **Visualization** | Plots monthly total revenue from `SalesSummary` and saves a bar chart. |
| **Performance Timing** | Tracks query execution times, reports the top 3 slowest, and auto-runs `EXPLAIN` on the slowest. |
| **Index Optimization** | Optionally creates indexes on configured columns. |

---

## Project Structure

```
chinook-de-pipeline/
├── data/
│   ├── db-quality-report.json   # Auto-generated null/quality report
│   └── schema.json              # Auto-generated schema documentation
├── queries/
│   ├── parameterised/           # SQL with ? placeholders
│   │   └── top-customer-by-revenue-param.sql
│   ├── pivots/                  # JSON pivot definitions
│   │   └── country-monthly-revenue.json
│   ├── summary/                 # SalesSummary DDL/DML
│   │   ├── build-sales-summary.sql
│   │   └── update-sales-summary.sql
│   ├── *.sql                    # Standard analytical queries
│   └── ...
├── query-results/               # Output CSVs and PNGs
├── scripts/
│   ├── pack-proj.sh             # Bundles project into a flat text file
│   └── wipe-logs.sh             # Truncates *.log files
├── src/
│   ├── config.py                # Paths, env vars, and constants
│   ├── discover.py              # Schema & data-quality introspection
│   ├── logger.py                # Logging setup (file + console)
│   ├── main.py                  # Pipeline orchestrator
│   ├── optimise.py              # Index creation
│   ├── queries.py               # Query runners (standard, param, pivot)
│   ├── summary.py               # SalesSummary build/update/validate
│   ├── timer.py                 # Query performance tracker
│   └── visualise.py             # Matplotlib charting
├── pyproject.toml               # Project metadata & dependencies
└── README.md
```

---

## Setup

### Requirements
- Python ≥ 3.12
- SQLite (`Chinook_Sqlite.sqlite` placed in `data/`)

### Install

```bash
pip install -e .
```

Or install the dependency group for development:

```bash
pip install -e ".[dev]"
```

### Environment Variables (optional)

Create a `.env` file to override defaults:

```bash
DB=Chinook_Sqlite.sqlite
DB_SCHEMA=schema.json
DATAFOLDER=data
QUERYFOLDER=queries
PIVOTQUERYFOLDER=pivots
PARAMQUERYFOLDER=parameterised
QUERYPARAM=2023,10          # year, limit for parameterized queries
OPTIMISECOLUMNS=Invoice:InvoiceDate
LOGFILE=pipeline.log
LOGLEVEL=INFO
```

---

## Usage

Run the full pipeline:

```bash
python -m src.main
```

On **first run** it builds the `SalesSummary` table from scratch. On subsequent runs it incrementally updates only new months and validates the totals match the source `Invoice` table.

---

## Query Catalog

### Standard Queries
| File | Purpose |
|---|---|
| `mom-revenue-growth.sql` | Month-over-month revenue growth % |
| `running-total-revenue-monthly.sql` | Cumulative revenue by month |
| `top-3-customer-by-revenue-2023.sql` | Top 3 customers in 2023 |
| `top-sales-employee.sql` | Revenue per support rep |
| `top-10-tracks-by-sales-v1.sql` | Top 10 tracks (dense rank) |
| `top-10-tracks-by-sales-v2.sql` | Top 10 tracks with artist name |
| `top-10-tracks-by-sales-for-genre.sql` | Top 10 tracks per genre |
| `tracks-not-sold.sql` | Tracks with zero sales |
| `highest-revenue-country.sql` | Single highest-revenue country |
| `countries-sales-categories.sql` | High / Average / Low sales classification |
| `customers-who-never-bought.sql` | Customers with no invoices |

### Parameterized Queries
| File | Parameters |
|---|---|
| `top-customer-by-revenue-param.sql` | `?` = year, `?` = limit |

### Pivot Queries
| File | Pivot |
|---|---|
| `country-monthly-revenue.json` | Monthly revenue pivoted by `BillingCountry` |

---

## Pivot JSON Structure

Pivot definitions live in `queries/pivots/` as `.json` files. Each file describes how to pull a full table from the database and reshape it with pandas.

### Schema

| Key | Type | Required | Description |
|---|---|---|---|
| `table_name` | string | Yes | Source table to select from (e.g., `Invoice`). |
| `date_column` | string | Yes | Column containing datetime values used for period bucketing (e.g., `InvoiceDate`). |
| `monthly` | boolean | Yes | `true` = bucket by `%Y-%m`; `false` = bucket by `%Y`. |
| `column_to_pivot` | string | Yes | Categorical column whose distinct values become the output columns (e.g., `BillingCountry`). |
| `column_to_agg` | string | Yes | Numeric column to aggregate (e.g., `Total`). |
| `aggfunc` | string | Yes | Pandas aggregation function: `sum`, `mean`, `count`, `max`, `min`, etc. |

### Example

`queries/pivots/country-monthly-revenue.json`

```json
{
    "table_name": "Invoice",
    "date_column": "InvoiceDate",
    "monthly": true,
    "column_to_pivot": "BillingCountry",
    "column_to_agg": "Total",
    "aggfunc": "sum"
}
```

**Result:** A CSV saved to `query-results/country-monthly-revenue.csv` where:
- **Rows** = `Month` (YYYY-MM)
- **Columns** = each distinct `BillingCountry`
- **Values** = `sum(Total)` for that month-country combination
- Missing combinations are filled with `0`.

---

## Pipeline Flow

1. **First-run check** — If `has_been_run` does not exist, build `SalesSummary`; otherwise update incrementally.
2. **Health check** — `PRAGMA integrity_check`.
3. **Data quality** — Null analysis per column, flagged if >50%.
4. **Optimization** — Create indexes on configured columns.
5. **Discovery** — Export full schema documentation.
6. **Query execution** — Run standard, parameterized, and pivot queries to CSV.
7. **Timing report** — Log top 3 slowest queries.
8. **Explain slowest** — Run `EXPLAIN` on the slowest query and save to CSV.
9. **Visualization** — Generate `monthly_revenue.png`.

---

## Development

Format & lint:

```bash
black src/
ruff check src/
sqlfluff lint queries/
```

