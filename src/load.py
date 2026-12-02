"""LOAD mərhələsi: təmiz datanı PostgreSQL ulduz sxeminə yükləyir."""
import pandas as pd
from sqlalchemy import create_engine, text

from config import CLEAN_FILE, SQL_DIR, db_url


def get_engine():
    return create_engine(db_url())


def create_schema(engine) -> None:
    ddl = (SQL_DIR / "01_schema.sql").read_text(encoding="utf-8")
    with engine.begin() as conn:
        conn.exec_driver_sql(ddl)


def load(df: pd.DataFrame, engine) -> None:
    cities = (df[["city", "region"]].drop_duplicates().sort_values("city")
              .rename(columns={"city": "city_name"}))
    products = df[["product_id", "product_name", "category"]].drop_duplicates("product_id")

    with engine.begin() as conn:
        cities.to_sql("cities", conn, if_exists="append", index=False)
        products.to_sql("products", conn, if_exists="append", index=False)
        city_ids = pd.read_sql("SELECT city_id, city_name FROM cities", conn)

    fact = df.merge(city_ids, left_on="city", right_on="city_name")
    fact = fact[["order_id", "order_date", "city_id", "product_id", "quantity", "unit_price",
                 "discount", "total_amount", "payment_method", "channel",
                 "customer_age", "customer_gender", "age_group"]]
    with engine.begin() as conn:
        fact.to_sql("sales", conn, if_exists="append", index=False, chunksize=2000, method="multi")


def main() -> None:
    df = pd.read_csv(CLEAN_FILE, parse_dates=["order_date"])
    engine = get_engine()
    create_schema(engine)
    load(df, engine)
    with engine.connect() as conn:
        for t in ("cities", "products", "sales"):
            n = conn.execute(text(f"SELECT COUNT(*) FROM {t}")).scalar()
            print(f"[load] {t}: {n:,} sətir")


if __name__ == "__main__":
    main()
