from pathlib import Path
import os

from dotenv import load_dotenv

load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DB = os.getenv("DB", "Chinook_Sqlite.sqlite")
DB_SCHEMA = os.getenv("DB_SCHEMA", "schema.json")
DATAFOLDER = os.getenv("DATAFOLDER", "data")
QUERYFOLDER = os.getenv("QUERYFOLDER", "queries")
PIVOTQUERYFOLDER = os.getenv("PIVOTQUERYFOLDER", "pivot")
QUERYEXTENSION = os.getenv("QUERYEXTENSION", ".sql")
PIVOTQUERYEXTENSION = os.getenv("PIVOTQUERYEXTENSION", ".json")
PARAMQUERYFOLDER = os.getenv("PARAMQUERYFOLDER", "parameterised")
OUPUTFOLDER = os.getenv("OUPUTFOLDER", "query-results")
DB_QUALITY_REPORT = os.getenv("DB_QUALITY_REPORT", "db-quality-report.json")
QUERYPARAM = (
    os.getenv("QUERYPARAM", "2023,10").split(",")[0],
    int(os.getenv("QUERYPARAM", "2023,10").split(",")[1]),
)
OPTIMISECOLUMNS = [
    item.split(":")
    for item in os.getenv("OPTIMISECOLUMNS", "Invoice:InvoiceDate,").split(",")
]
HAS_BEEN_RUN_B4 = os.getenv("HAS_BEEN_RUN_B4", "has_been_run")


HAS_BEEN_RUN_B4_PATH = PROJECT_ROOT / HAS_BEEN_RUN_B4
DATA_PATH = PROJECT_ROOT / DATAFOLDER
SQL_PATH = PROJECT_ROOT / QUERYFOLDER
PIVOT_PATH = SQL_PATH / PIVOTQUERYFOLDER
PARAMSQL_PATH = SQL_PATH / PARAMQUERYFOLDER
DB_PATH = DATA_PATH / DB
DB_QR_PATH = DATA_PATH / DB_QUALITY_REPORT
DB_SCHEMA_PATH = DATA_PATH / DB_SCHEMA
OUTPUTPATH = PROJECT_ROOT / OUPUTFOLDER
BUILD_SUMMARY_SQL_PATH = SQL_PATH / "summary" / "build-sales-summary.sql"
UPDATE_SUMMARY_SQL_PATH = SQL_PATH / "summary" / "update-sales-summary.sql"

LOGFILE = os.getenv("LOGFILE", "pipeline.log")
LOGLEVEL = os.getenv("LOGLEVEL", "INFO")
