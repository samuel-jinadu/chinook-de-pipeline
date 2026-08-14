from pathlib import Path
from src.config import OUTPUTPATH, QUERYPARAM
from src.discover import get_db
from src.timer import QueryTimer
import pandas as pd

# import sqlite3
from src.logger import getLogger
import json

# import time

logger = getLogger(__name__)

timer = QueryTimer()


def query_to_csv(path: Path):
    timer.start(path.name)
    query = None
    output_path = OUTPUTPATH / f"{path.stem}.csv"
    with open(path, "r") as file:
        query = file.read()
    if query == None:
        logger.error(
            f"Issue with file at '{path}': Either its empty or cannot be opened due to  permission errors!"
        )
    with get_db() as conn:
        df = pd.read_sql(query, con=conn)
        logger.info(f"Processed {len(df)} rows!")
        df.to_csv(output_path)
        timer.stop(path.name)
        # logger.info(f"Finished query for '{path.name}' in {time.perf_counter() - start:.4f}s ")


def explain_slowest_query(path: Path):
    query = None
    output_path = OUTPUTPATH / f"{path.stem}-explanation.csv"
    with open(path, "r") as file:
        query = file.read()
        query = "EXPLAIN " + query
    if query == None:
        logger.error(
            f"Issue with file at '{path}': Either its empty or cannot be opened due to  permission errors!"
        )
    with get_db() as conn:
        df = pd.read_sql(query, con=conn)
        df.to_csv(output_path)


def parametised_query_to_csv(path: Path):
    timer.start(path.name)
    # start = time.perf_counter()
    logger.info(f"Starting query for '{path.name}'")
    query = None
    output_path = OUTPUTPATH / f"{path.stem}.csv"
    with open(path, "r") as file:
        query = file.read()
    if query == None:
        logger.error(
            f"Issue with file at '{path}': Either its empty or cannot be opened due to  permission errors!"
        )
    with get_db() as conn:
        df = pd.read_sql(query, con=conn, params=QUERYPARAM)
        logger.info(f"Processed {len(df)} rows!")
        df.to_csv(output_path)
        timer.stop(path.name)


def pivot_query_to_csv(path: Path):
    # {
    #     table_name: str,
    #     date_column: str
    #     monthly: bool
    #     column_to_pivot: str
    #     column_to_agg: str,
    #     aggfunc: str
    # }
    # timer.start(path.name)
    # logger.info(f"Starting query for '{path.name}'")
    pivot_info = None
    with open(path, "r") as file:
        pivot_info = json.load(file)

    if not set(pivot_info.keys()).issubset(
        [
            "table_name",
            "date_column",
            "monthly",
            "column_to_pivot",
            "column_to_agg",
            "aggfunc",
        ]
    ):
        logger.error(f"Pivot declaration is invalid skipping: {path.name} ")

    output_path = OUTPUTPATH / f"{path.stem}.csv"

    with get_db() as conn:
        # logger.info(f"Table name: '{pivot_info['table_name']}'")
        df = pd.read_sql(
            f"SELECT * FROM {pivot_info['table_name']}",
            con=conn,
            parse_dates=pivot_info["date_column"],
        )
        if pivot_info["monthly"]:
            df["Month"] = df[pivot_info["date_column"]].dt.strftime("%Y-%m")
            pivot_df = pd.pivot_table(
                data=df,
                index="Month",
                columns=pivot_info["column_to_pivot"],
                values=pivot_info["column_to_agg"],
                aggfunc=pivot_info["aggfunc"],
                fill_value=0,
            )
            logger.info(f"Processed {len(pivot_df)} rows!")
            pivot_df.to_csv(output_path)

        else:
            df["Year"] = df[pivot_info["date_column"]].dt.strftime("%Y")
            pivot_df = pd.pivot_table(
                data=df,
                index="Year",
                columns=pivot_info["column_to_pivot"],
                values=pivot_info["column_to_agg"],
                aggfunc=pivot_info["aggfunc"],
                fill_value=0,
            )
            logger.info(f"Processed {len(pivot_df)} rows!")
            pivot_df.to_csv(output_path)
        # logger.info(f"Finished query for {path.name} ")
        # logger.info(f"Finished query for '{path.name}' in {time.perf_counter() - start:.4f}s ")
        # timer.stop(path.name)
