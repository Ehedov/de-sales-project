"""EXTRACT mərhələsi.

Azərbaycan pərakəndə satış şəbəkəsinin 2024-2025-ci illər üzrə satış əməliyyatlarını
simulyasiya edən xam dataset yaradılır və CSV-yə yazılır. Real mənbələrdə olduğu kimi
datasetə qəsdən "çirk" əlavə olunur: boş dəyərlər, dublikatlar, yazılış fərqləri,
mənfi miqdarlar, anomal qiymətlər və müxtəlif tarix formatları.
Sonra CSV Pandas DataFrame-ə yüklənir.
"""
import numpy as np
import pandas as pd

from config import RAW_FILE

SEED = 42
N_RECORDS = 12_000

CITIES = {  # şəhər: (region, çəki)
    "Bakı": ("Abşeron-Xızı", 0.42),
    "Sumqayıt": ("Abşeron-Xızı", 0.09),
    "Gəncə": ("Gəncə-Daşkəsən", 0.11),
    "Mingəçevir": ("Mərkəzi Aran", 0.05),
    "Şəki": ("Şəki-Zaqatala", 0.06),
    "Lənkəran": ("Lənkəran-Astara", 0.07),
    "Şirvan": ("Şirvan-Salyan", 0.05),
    "Quba": ("Quba-Xaçmaz", 0.05),
    "Naxçıvan": ("Naxçıvan", 0.06),
    "Qəbələ": ("Şəki-Zaqatala", 0.04),
}

PRODUCTS = [  # (id, ad, kateqoriya, baza qiymət AZN)
    (101, "Smartfon", "Elektronika", 650.0),
    (102, "Noutbuk", "Elektronika", 1450.0),
    (103, "Qulaqlıq", "Elektronika", 85.0),
    (104, "Televizor", "Elektronika", 980.0),
    (201, "Soyuducu", "Məişət texnikası", 1150.0),
    (202, "Paltaryuyan", "Məişət texnikası", 890.0),
    (203, "Tozsoran", "Məişət texnikası", 260.0),
    (301, "Kişi gödəkçəsi", "Geyim", 140.0),
    (302, "Qadın ayaqqabısı", "Geyim", 95.0),
    (303, "Uşaq geyimi", "Geyim", 45.0),
    (401, "Çay dəsti", "Ev və mətbəx", 55.0),
    (402, "Qab-qacaq dəsti", "Ev və mətbəx", 120.0),
    (403, "Yataq dəsti", "Ev və mətbəx", 75.0),
    (501, "Kitab", "Kitab və dəftərxana", 18.0),
    (502, "Məktəb çantası", "Kitab və dəftərxana", 40.0),
]

PAYMENTS = ["Kart", "Nağd", "Kredit", "Taksit"]
CHANNELS = ["Mağaza", "Onlayn"]


def generate_raw(n: int = N_RECORDS, seed: int = SEED) -> pd.DataFrame:
    rng = np.random.default_rng(seed)

    city_names = list(CITIES)
    city_w = np.array([CITIES[c][1] for c in city_names])
    cities = rng.choice(city_names, size=n, p=city_w / city_w.sum())

    # Ucuz məhsullar daha tez-tez alınır
    prices = np.array([p[3] for p in PRODUCTS])
    prod_w = 1 / np.sqrt(prices)
    prod_idx = rng.choice(len(PRODUCTS), size=n, p=prod_w / prod_w.sum())

    # Tarixlər: noyabr-dekabr (kampaniya) və avqust (məktəb) aylarında satış artır
    days = pd.date_range("2024-01-01", "2025-12-31", freq="D")
    season = np.ones(len(days))
    season[days.month.isin([11, 12])] = 1.8
    season[days.month == 8] = 1.3
    season *= np.linspace(1.0, 1.25, len(days))  # illik artım trendi
    dates = rng.choice(days, size=n, p=season / season.sum())

    quantity = rng.choice([1, 1, 1, 1, 2, 2, 3, 4, 5], size=n)
    base = prices[prod_idx]
    unit_price = np.round(base * rng.normal(1.0, 0.07, size=n), 2)
    discount = rng.choice([0, 0, 0, 0.05, 0.10, 0.15, 0.20], size=n)
    channel = rng.choice(CHANNELS, size=n, p=[0.68, 0.32])
    payment = rng.choice(PAYMENTS, size=n, p=[0.45, 0.30, 0.15, 0.10])
    age = np.clip(rng.normal(36, 11, size=n).round(), 16, 80).astype(float)
    gender = rng.choice(["K", "Q"], size=n)

    df = pd.DataFrame({
        "order_id": np.arange(100001, 100001 + n),
        "order_date": pd.to_datetime(dates).strftime("%Y-%m-%d"),
        "city": cities,
        "product_id": [PRODUCTS[i][0] for i in prod_idx],
        "product_name": [PRODUCTS[i][1] for i in prod_idx],
        "category": [PRODUCTS[i][2] for i in prod_idx],
        "quantity": quantity,
        "unit_price": unit_price,
        "discount": discount,
        "payment_method": payment,
        "channel": channel,
        "customer_age": age,
        "customer_gender": gender,
    })
    df["total_amount"] = np.round(df.quantity * df.unit_price * (1 - df.discount), 2)
    return inject_noise(df, rng)


def inject_noise(df: pd.DataFrame, rng: np.random.Generator) -> pd.DataFrame:
    """Real həyatdakı keyfiyyət problemlərini təqlid edir."""
    df = df.copy()
    n = len(df)

    def pick(frac):
        return rng.choice(n, size=int(n * frac), replace=False)

    df.loc[pick(0.04), "customer_age"] = np.nan
    df.loc[pick(0.03), "payment_method"] = np.nan
    df.loc[pick(0.01), "customer_gender"] = np.nan

    # Şəhər adlarının fərqli yazılışı
    variants = {"Bakı": ["baki", " BAKI ", "Baku"], "Gəncə": ["gence", "Ganja"],
                "Sumqayıt": ["sumqayit"], "Şəki": ["Seki"], "Lənkəran": ["lenkeran"]}
    for canon, alts in variants.items():
        idx = df.index[df.city == canon]
        sel = rng.choice(idx, size=int(len(idx) * 0.06), replace=False)
        df.loc[sel, "city"] = rng.choice(alts, size=len(sel))

    # Mənfi / sıfır miqdar (qaytarma və ya səhv giriş)
    df.loc[pick(0.008), "quantity"] = rng.choice([0, -1, -2])
    # Anomal qiymətlər (vergül səhvi: x100)
    out = pick(0.006)
    df.loc[out, "unit_price"] = df.loc[out, "unit_price"] * 100
    # Fərqli tarix formatı
    fmt = pick(0.05)
    df.loc[fmt, "order_date"] = pd.to_datetime(df.loc[fmt, "order_date"]).dt.strftime("%d/%m/%Y")

    # Dublikat sətirlər
    dups = df.loc[pick(0.015)]
    df = pd.concat([df, dups], ignore_index=True)
    return df.sample(frac=1, random_state=7).reset_index(drop=True)


def load_raw() -> pd.DataFrame:
    """Xam CSV faylını Pandas DataFrame-ə yükləyir."""
    return pd.read_csv(RAW_FILE, encoding="utf-8")


def main() -> pd.DataFrame:
    df = generate_raw()
    df.to_csv(RAW_FILE, index=False, encoding="utf-8")
    raw = load_raw()
    print(f"[extract] {len(raw):,} qeyd yazıldı -> {RAW_FILE.name}")
    print(f"[extract] sütunlar: {list(raw.columns)}")
    return raw


if __name__ == "__main__":
    main()
