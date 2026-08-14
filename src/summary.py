from src.discover import get_db
from src.config import BUILD_SUMMARY_SQL_PATH, UPDATE_SUMMARY_SQL_PATH

# from pathlib import Path
from src.logger import getLogger
from src.visualise import plot_monthly_revenue

# import pandas as pd

logger = getLogger(__name__)


def build_summary():
    query = None
    with open(BUILD_SUMMARY_SQL_PATH, "r") as file:
        query = file.read()
    if query == None:
        logger.error(
            f"Issue with file at '{BUILD_SUMMARY_SQL_PATH}': Either its empty or cannot be opened due to  permission errors!"
        )
    with get_db() as conn:
        cur = conn.execute(query)
        if cur.rowcount > 0:
            logger.info(f"Built summary with {cur.rowcount} rows")
    plot_monthly_revenue()


def should_be_updated(year_month: str):
    with get_db() as conn:
        return (
            conn.execute(
                'SELECT MAX(strftime("%Y-%m", InvoiceDate)) FROM Invoice'
            ).fetchall()[0][0]
            > year_month
        )


def update_summary(year_month: str):
    if not should_be_updated(year_month):
        return
    query = None
    with open(UPDATE_SUMMARY_SQL_PATH, "r") as file:
        query = file.read()
    if query == None:
        logger.error(
            f"Issue with file at '{UPDATE_SUMMARY_SQL_PATH}': Either its empty or cannot be opened due to  permission errors!"
        )
    with get_db() as conn:
        cur = conn.execute(query, (str(year_month),))
        logger.info(f"Updated summary with {cur.rowcount} rows")
        validate_update(year_month)
    plot_monthly_revenue(year_month)


def validate_update(year_month: str | int):
    with get_db() as conn:
        query = 'SELECT SUM(Total) FROM Invoice WHERE strftime("%Y-%m", InvoiceDate) > ?'  # source of truth
        truth = conn.execute(query, (str(year_month),)).fetchall()[0][0]
        query = "SELECT SUM(Revenue) FROM SalesSummary WHERE YearMonth > ?"  # liar
        lies = conn.execute(query, (str(year_month),)).fetchall()[0][0]
        if abs(int(truth) - int(lies)) > 1:
            logger.error(f"The update for {year_month} is invalid! It lies!")
