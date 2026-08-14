import sqlite3
from src.logger import getLogger
from src.config import DB_PATH, OPTIMISECOLUMNS
from src.discover import get_db

logger = getLogger(__name__)


def optimise():
    with get_db() as conn:
        for address in OPTIMISECOLUMNS:
            if len(address) < 2:
                continue
            table = address[0].strip()
            column = address[1].strip()
            logger.info(f"Making index for {table}:{column}")
            conn.execute(
                f"CREATE INDEX IF NOT EXISTS IFK_{table + column} ON {table} ({column})"
            )
