from pathlib import Path
import json
from src.config import DB_PATH, DB_SCHEMA_PATH, DB_QR_PATH
import sqlite3
from src.logger import getLogger
from contextlib import contextmanager

# LOGLEVEL="DEBUG"

logger = getLogger(__name__)
# logger.setLevel("DEBUG")


def discover():
    with get_db() as con:
        logger.info("Building schema doc...")
        cur = con.cursor()
        tables = cur.execute(
            "SELECT name FROM sqlite_master WHERE type='table';"
        ).fetchall()
        # logger.debug(tables)

        tables_info = [
            {"name": table[0], "info": table_info(cur, table[0])} for table in tables
        ]
        # logger.debug(json.dumps(tables_info, indent=4))

        tables_foreign_key_list = [
            {"name": table[0], "foreign_keys": table_foreign_key_list(cur, table[0])}
            for table in tables
        ]

        tables_indexes = [
            {
                "name": table[0],
                "indexes": table_indexes(cur, table[0]),
                "indexes-info": [
                    {
                        "index-name": table_index[1],
                        "index-info": table_index_info(cur, table_index[1]),
                    }
                    for table_index in table_indexes(cur, table[0])
                ],
            }
            for table in tables
        ]

        schema_doc = {
            "tables": [table[0] for table in tables],
            "tables_info": tables_info,
            "tables_foreign_key_list": tables_foreign_key_list,
            "tables_indexes": tables_indexes,
        }
        logger.info(f"Saving schema documentation to {DB_SCHEMA_PATH}")
        save_json(schema_doc, DB_SCHEMA_PATH)


def table_info(cur: sqlite3.Cursor, table_name: str):
    return cur.execute(f"PRAGMA table_info('{table_name}')").fetchall()


def table_foreign_key_list(cur: sqlite3.Cursor, table_name: str):
    return cur.execute(f"PRAGMA foreign_key_list('{table_name}')").fetchall()


def table_indexes(cur: sqlite3.Cursor, table_name: str):
    return cur.execute(f"PRAGMA index_list('{table_name}')").fetchall()


def table_index_info(cur: sqlite3.Cursor, index_name: str):
    return cur.execute(f"PRAGMA index_info('{index_name}')").fetchall()


def save_json(to_save: dict, path: Path):
    with open(path, "w") as f:
        json.dump(to_save, f)


def check_db_health():
    with get_db() as conn:
        result = conn.execute("PRAGMA integrity_check;").fetchall()
        if result[0][0] == "ok":
            logger.info("DB is healthy")
            return True
        else:
            logger.error(f"DB is corrupted: {json.dumps(result)}")
            return False


def data_quality_report():
    report = {}
    logger.info("Building report..")
    with get_db() as conn:
        cur = conn.cursor()

        for table in extract_tables(cur):
            result = [
                {
                    "column": column,
                    "nulls": cur.execute(
                        f"SELECT COUNT(*) - COUNT({column}), COUNT(*)  FROM {table}"
                    ).fetchall()[0][0],
                    "total_rows": cur.execute(
                        f"SELECT COUNT(*) - COUNT({column}), COUNT(*)  FROM {table}"
                    ).fetchall()[0][1],
                }
                for column in extract_columns(cur, table)
            ]

            for item in result:
                if item["nulls"] > 0:
                    item["null_percentage"] = (item["nulls"] / item["total_rows"]) * 100
                    if item["null_percentage"] > 50:
                        item["flag"] = "too-many-nulls"
                    elif item["null_percentage"] == 100:
                        item["flag"] = "all-nulls"

                else:
                    item["null_percentage"] = 0.0

            [
                logger.warning(
                    f"column '{item['column']}' of table '{table}' has '{item['nulls']}' nulls!"
                )
                for item in result
                if item["nulls"] != 0
            ]
            [
                logger.warning(
                    f"column '{item['column']}' of table '{table}' has high percentage of nulls at '{(item['nulls'] / item['total_rows']) * 100:.2g}%'!"
                )
                for item in result
                if item["nulls"] != 0 and ((item["nulls"] / item["total_rows"]) > 0.5)
            ]
            [
                logger.warning(
                    f"column '{item['column']}' of table '{table}' has 'ALL' nulls!"
                )
                for item in result
                if item["total_rows"] - item["nulls"] == 0
            ]

            report[table] = result
    logger.info(f"Saving report to {DB_QR_PATH}")
    save_json(report, DB_QR_PATH)
    return report


def extract_tables(cur: sqlite3.Cursor):
    tables = cur.execute(
        "SELECT name FROM sqlite_master WHERE type='table';"
    ).fetchall()
    return [table[0] for table in tables]


def extract_columns(cur: sqlite3.Cursor, table: str):
    return [
        col[0] for col in cur.execute(f"SELECT * FROM {table} LIMIT 0;").description
    ]


@contextmanager
def get_db():
    conn = sqlite3.connect(DB_PATH)
    try:
        yield conn
    finally:
        conn.close()


if __name__ == "__main__":
    discover()
