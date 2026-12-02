"""SQL analitik sorğularını icra edir və nəticələri reports/sql_results/ qovluğuna yazır."""
import re

import pandas as pd
from sqlalchemy import text

from config import REPORTS_DIR, SQL_DIR
from load import get_engine

OUT_DIR = REPORTS_DIR / "sql_results"


def split_queries(sql: str) -> list[tuple[str, str]]:
    """'-- Qn. başlıq' şərhləri ilə ayrılmış sorğuları (ad, sql) cütlərinə bölür."""
    parts = re.split(r"^-- (Q\d+)\. ", sql, flags=re.M)
    out = []
    for i in range(1, len(parts), 2):
        title, body = parts[i + 1].split("\n", 1)
        out.append((f"{parts[i]}_{title.strip()}", body.strip().rstrip(";")))
    return out


def main() -> dict[str, pd.DataFrame]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    sql = (SQL_DIR / "02_analytics.sql").read_text(encoding="utf-8")
    results = {}
    with get_engine().connect() as conn:
        for name, query in split_queries(sql):
            df = pd.read_sql(text(query), conn)
            key = name.split("_", 1)[0]
            results[key] = df
            df.to_csv(OUT_DIR / f"{key}.csv", index=False)
            print(f"\n=== {name} ===")
            print(df.head(12).to_string(index=False))
    return results


if __name__ == "__main__":
    main()
