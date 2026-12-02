"""TRANSFORM mərhələsi: NumPy ilə statistik göstəricilər və məlumatların təmizlənməsi."""
import numpy as np
import pandas as pd

from config import CLEAN_FILE, REPORTS_DIR
from extract import CITIES, load_raw

CITY_MAP = {"baki": "Bakı", "bakı": "Bakı", "baku": "Bakı",
            "gence": "Gəncə", "gəncə": "Gəncə", "ganja": "Gəncə",
            "sumqayit": "Sumqayıt", "sumqayıt": "Sumqayıt",
            "seki": "Şəki", "şəki": "Şəki",
            "lenkeran": "Lənkəran", "lənkəran": "Lənkəran"}

NUMERIC = ["quantity", "unit_price", "discount", "customer_age", "total_amount"]


def numpy_stats(df: pd.DataFrame) -> pd.DataFrame:
    """Hər rəqəmsal sütun üçün NumPy ilə təsviri statistika."""
    rows = []
    for col in NUMERIC:
        x = df[col].to_numpy(dtype=float)
        x = x[~np.isnan(x)]
        q1, q3 = np.percentile(x, [25, 75])
        mean, std = np.mean(x), np.std(x, ddof=1)
        rows.append({
            "column": col,
            "count": x.size,
            "mean": mean,
            "median": np.median(x),
            "std": std,
            "min": np.min(x),
            "q1": q1,
            "q3": q3,
            "max": np.max(x),
            "iqr": q3 - q1,
            "skewness": np.mean(((x - mean) / std) ** 3),
            "cv_pct": std / mean * 100 if mean else np.nan,
        })
    return pd.DataFrame(rows).round(3)


def quality_report(df: pd.DataFrame) -> dict:
    return {
        "rows": len(df),
        "duplicates": int(df.duplicated().sum()),
        "missing": df.isna().sum()[lambda s: s > 0].to_dict(),
        "non_positive_qty": int((df.quantity <= 0).sum()),
        "unknown_cities": int((~df.city.isin(CITIES)).sum()),
    }


def clean(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    log = {}
    df = df.copy()

    # 1. Dublikatlar
    before = len(df)
    df = df.drop_duplicates()
    log["dublikat_silindi"] = before - len(df)

    # 2. Şəhər adlarının standartlaşdırılması
    key = df.city.str.strip().str.lower()
    df["city"] = key.map(CITY_MAP).fillna(df.city.str.strip())
    log["namelum_seher"] = int((~df.city.isin(CITIES)).sum())

    # 3. Tarixlərin vahid formata salınması (YYYY-MM-DD və DD/MM/YYYY)
    iso = pd.to_datetime(df.order_date, format="%Y-%m-%d", errors="coerce")
    dmy = pd.to_datetime(df.order_date, format="%d/%m/%Y", errors="coerce")
    df["order_date"] = iso.fillna(dmy)
    log["etibarsiz_tarix"] = int(df.order_date.isna().sum())
    df = df.dropna(subset=["order_date"])

    # 4. Qeyri-müsbət miqdarlar silinir
    bad_qty = df.quantity <= 0
    log["menfi_miqdar_silindi"] = int(bad_qty.sum())
    df = df[~bad_qty]

    # 5. Qiymət anomaliyaları: məhsul üzrə median-dan 3*IQR kənar -> median ilə əvəz
    grp = df.groupby("product_id").unit_price
    med = grp.transform("median")
    q1, q3 = grp.transform(lambda s: np.percentile(s, 25)), grp.transform(lambda s: np.percentile(s, 75))
    iqr = q3 - q1
    outlier = (df.unit_price > q3 + 3 * iqr) | (df.unit_price < q1 - 3 * iqr)
    log["qiymet_anomaliyasi_duzeldildi"] = int(outlier.sum())
    df["unit_price"] = np.where(outlier, med, df.unit_price)

    # 6. Boş dəyərlər
    log["bos_yas_dolduruldu"] = int(df.customer_age.isna().sum())
    df["customer_age"] = df.customer_age.fillna(np.nanmedian(df.customer_age)).astype(int)
    log["bos_odenis_dolduruldu"] = int(df.payment_method.isna().sum())
    df["payment_method"] = df.payment_method.fillna("Naməlum")
    df["customer_gender"] = df.customer_gender.fillna("N")

    # 7. Məbləğin yenidən hesablanması və yeni sütunlar
    df["total_amount"] = np.round(df.quantity * df.unit_price * (1 - df.discount), 2)
    df["region"] = df.city.map(lambda c: CITIES[c][0])
    df["age_group"] = pd.cut(df.customer_age, bins=[0, 24, 34, 44, 54, 120],
                             labels=["16-24", "25-34", "35-44", "45-54", "55+"])
    df = df.sort_values("order_id").reset_index(drop=True)
    log["yekun_qeyd"] = len(df)
    return df, log


def main() -> pd.DataFrame:
    raw = load_raw()
    print("[transform] xam keyfiyyət:", quality_report(raw))
    numpy_stats(raw).to_csv(REPORTS_DIR / "stats_raw.csv", index=False)

    df, log = clean(raw)
    for k, v in log.items():
        print(f"[transform] {k}: {v}")

    stats = numpy_stats(df)
    stats.to_csv(REPORTS_DIR / "stats_clean.csv", index=False)
    print(stats.to_string(index=False))

    corr = np.corrcoef(df[["quantity", "unit_price", "discount", "customer_age", "total_amount"]]
                       .to_numpy(dtype=float), rowvar=False)
    pd.DataFrame(corr, index=NUMERIC, columns=NUMERIC).round(3).to_csv(REPORTS_DIR / "correlation.csv")

    df.to_csv(CLEAN_FILE, index=False, date_format="%Y-%m-%d")
    print(f"[transform] təmiz data -> {CLEAN_FILE.name} ({len(df):,} qeyd)")
    return df


if __name__ == "__main__":
    main()
