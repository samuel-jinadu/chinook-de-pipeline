from src.logger import getLogger, setup_logging
from src.queries import (
    query_to_csv,
    pivot_query_to_csv,
    parametised_query_to_csv,
    timer,
    explain_slowest_query,
)
from src.config import (
    SQL_PATH,
    QUERYEXTENSION,
    PIVOT_PATH,
    PIVOTQUERYEXTENSION,
    PARAMSQL_PATH,
    HAS_BEEN_RUN_B4_PATH,
)
from src.discover import check_db_health, data_quality_report, discover, get_db
from src.optimise import optimise
from src.summary import build_summary, update_summary
from src.visualise import plot_monthly_revenue
from pathlib import Path
import sys

setup_logging()
logger = getLogger(__name__)


def main():
    first_run = not Path(HAS_BEEN_RUN_B4_PATH).exists()
    if first_run:
        build_summary()
        # plot_monthly_revenue()
        with open(HAS_BEEN_RUN_B4_PATH, "w") as f:
            f.write("")
    else:
        with get_db() as conn:
            update_summary(
                conn.execute(f"SELECT MAX(YearMonth) FROM SalesSummary").fetchall()[0][
                    0
                ]
            )

    if not check_db_health():
        logger.error("Aborting pipeline because of corrupt database!")
        return 0
    data_quality_report()
    optimise()
    discover()
    for sql_path in Path(SQL_PATH).glob(f"*{QUERYEXTENSION}"):
        query_to_csv(sql_path)
    for sql_path in Path(PARAMSQL_PATH).glob(f"*{QUERYEXTENSION}"):
        parametised_query_to_csv(sql_path)
    for pivot_path in Path(PIVOT_PATH).glob(f"*{PIVOTQUERYEXTENSION}"):
        logger.info(f"Processing {pivot_path}")
        pivot_query_to_csv(pivot_path)
    logger.info(f"The top 3 slowest queries are: {timer.identify_slowest3()}")
    slowest_query_filename = timer.identify_slowest()
    logger.info(f"Running EXPLAIN for slowest query: {slowest_query_filename}")
    if "param" in slowest_query_filename:
        explain_slowest_query(PARAMSQL_PATH / slowest_query_filename)
    else:
        explain_slowest_query(SQL_PATH / slowest_query_filename)
    return 0


if __name__ == "__main__":
    sys.exit(main())
