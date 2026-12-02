"""Layihə konfiqurasiyası: qovluq yolları və PostgreSQL bağlantı parametrləri."""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
REPORTS_DIR = BASE_DIR / "reports"
FIGURES_DIR = REPORTS_DIR / "figures"
SQL_DIR = BASE_DIR / "sql"

RAW_FILE = RAW_DIR / "sales_raw.csv"
CLEAN_FILE = PROCESSED_DIR / "sales_clean.csv"

# Bağlantı parametrləri mühit dəyişənlərindən oxunur (.env faylı git-ə düşmür)
DB = {
    "host": os.getenv("PGHOST", "localhost"),
    "port": os.getenv("PGPORT", "5432"),
    "user": os.getenv("PGUSER", "de_user"),
    "password": os.getenv("PGPASSWORD", "de_pass"),
    "dbname": os.getenv("PGDATABASE", "sales_db"),
}


def db_url() -> str:
    return (
        f"postgresql+psycopg2://{DB['user']}:{DB['password']}"
        f"@{DB['host']}:{DB['port']}/{DB['dbname']}"
    )


for d in (RAW_DIR, PROCESSED_DIR, FIGURES_DIR):
    d.mkdir(parents=True, exist_ok=True)
