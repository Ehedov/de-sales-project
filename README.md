# Azərbaycan Pərakəndə Satış Datası — Data Engineering Layihəsi

## Layihə haqqında
Təsvir: Azərbaycanın 10 şəhəri üzrə pərakəndə satışların analitik təhlili — 2024–2025-ci illər üzrə 12 000 satış əməliyyatı əsasında ETL pipeline (Python → PostgreSQL).

Layihə tam ETL dövrünü əhatə edir:

1. **Extract** — Python ilə 12 180 sətirlik xam dataset əldə edilir və Pandas DataFrame-ə yüklənir.
2. **Transform** — NumPy ilə statistik göstəricilər hesablanır, məlumatlar təmizlənir.
3. **Load** — təmiz data PostgreSQL-də ulduz sxeminə (star schema) yüklənir.
4. **Analytics** — 6 analitik SQL sorğusu icra olunur.
5. **Visualization** — 4 qrafik hazırlanır.

## Texnologiyalar
Python, Pandas, NumPy, PostgreSQL, Git

| Alət | Versiya | Təyinat |
|---|---|---|
| Python | 3.13 | Əsas dil |
| Pandas | 3.1 | DataFrame əməliyyatları |
| NumPy | 2.5 | Statistik hesablamalar |
| Matplotlib | 3.11 | Qrafiklər |
| SQLAlchemy + psycopg2 | 2.1 / 2.9 | PostgreSQL bağlantısı |
| PostgreSQL | 16 (Docker) | Verilənlər bazası |

## Layihənin strukturu
```
de-sales-project/
├── data/
│   ├── raw/sales_raw.csv            # xam dataset (12 180 sətir)
│   └── processed/sales_clean.csv    # təmiz dataset (11 904 sətir)
├── sql/
│   ├── 01_schema.sql                # cədvəllər, açarlar, indekslər
│   └── 02_analytics.sql             # analitik sorğular (Q1–Q6)
├── src/
│   ├── config.py                    # yollar və DB parametrləri
│   ├── extract.py                   # məlumatların əldə edilməsi
│   ├── transform.py                 # NumPy statistikası + təmizləmə
│   ├── load.py                      # PostgreSQL-ə yükləmə
│   ├── analysis.py                  # SQL sorğularının icrası
│   └── visualize.py                 # qrafiklər
├── reports/
│   ├── stats_raw.csv / stats_clean.csv / correlation.csv
│   ├── sql_results/Q1..Q6.csv
│   └── figures/*.png
├── docs/Yekun_Hesabat.docx          # yekun hesabat (Word)
├── main.py                          # bütün pipeline
├── docker-compose.yml
├── requirements.txt
├── .env.example
└── .gitignore
```

## Quraşdırma və işə salma
```bash
# 1. PostgreSQL konteyneri
docker volume create de_pgdata
docker compose up -d

# 2. Virtual mühit
py -m venv .venv
.venv\Scripts\activate          # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt

# 3. Pipeline
python main.py
```
Bağlantı parametrləri `PGHOST`, `PGPORT`, `PGUSER`, `PGPASSWORD`, `PGDATABASE`
mühit dəyişənlərindən oxunur (nümunə: `.env.example`).

**DataGrip bağlantısı:** Host `localhost`, Port `5432`, Database `sales_db`, User `de_user`, Password `de_pass`.

## Dataset
| Sütun | Tip | Təsvir |
|---|---|---|
| order_id | int | Sifariş nömrəsi |
| order_date | date | Sifariş tarixi |
| city / region | text | Şəhər və iqtisadi region |
| product_id / product_name / category | int / text | Məhsul |
| quantity | int | Miqdar |
| unit_price | numeric | Vahid qiymət (AZN) |
| discount | numeric | Endirim (0–0.20) |
| total_amount | numeric | Yekun məbləğ = quantity × unit_price × (1 − discount) |
| payment_method | text | Kart / Nağd / Kredit / Taksit |
| channel | text | Mağaza / Onlayn |
| customer_age / age_group / customer_gender | int / text | Müştəri |

Dataset `src/extract.py` tərəfindən sabit `seed=42` ilə yaradılır (təkrarlana bilən nəticə).
Real mənbələri təqlid etmək üçün dataya qəsdən keyfiyyət problemləri əlavə olunur.

## Məlumatların təmizlənməsi
| Problem | Say | Həll |
|---|---|---|
| Dublikat sətirlər | 180 | `drop_duplicates()` |
| Şəhər adlarının fərqli yazılışı (`baki`, `Baku`, `Ganja`…) | 546 | Lüğət əsasında standartlaşdırma |
| Fərqli tarix formatı (`DD/MM/YYYY`) | ~600 | İki formatla parse, vahid `DATE` |
| Qeyri-müsbət miqdar | 96 | Silindi |
| Qiymət anomaliyaları (×100) | 73 | Məhsul üzrə 3×IQR qaydası → median ilə əvəz |
| Boş yaş | 475 | Median ilə dolduruldu |
| Boş ödəniş üsulu | 357 | `Naməlum` |

Nəticə: **12 180 → 11 904** keyfiyyətli qeyd.

## SQL analitik sorğular (`sql/02_analytics.sql`)
| # | Sorğu | İstifadə olunan SQL imkanları |
|---|---|---|
| Q1 | Kateqoriyalar üzrə gəlir və pay | JOIN, GROUP BY, `SUM() OVER ()` |
| Q2 | Aylıq gəlir, MoM artım, kumulyativ gəlir | CTE, `LAG()`, `DATE_TRUNC` |
| Q3 | Hər regionda TOP-3 məhsul | `RANK() OVER (PARTITION BY …)` |
| Q4 | Onlayn vs Mağaza (illər üzrə) | `EXTRACT`, çoxsütunlu GROUP BY |
| Q5 | Yaş qrupları üzrə ödəniş üsulu | `COUNT(*) FILTER (WHERE …)` |
| Q6 | Orta gəlirdən yuxarı şəhərlər | Subquery, `HAVING` |

## Əsas nəticələr
- **Elektronika** (40.6%) və **məişət texnikası** (32.1%) gəlirin ~73%-ni təşkil edir, halbuki sifarişlərin yalnız ~24%-i bu kateqoriyalardadır.
- Noyabr–dekabr aylarında gəlir orta səviyyədən təxminən 2 dəfə yüksəkdir (kampaniya mövsümü); avqustda "məktəbə hazırlıq" artımı müşahidə olunur.
- 2025-ci ildə gəlir 2024-cü ilə nisbətən artıb; onlayn kanal ümumi gəlirin ~33%-ni təşkil edir, orta çeki isə mağazadan bir qədər yüksəkdir.
- Sifariş məbləğləri güclü sağa çəkilmiş paylanmaya malikdir (skewness ≈ 4.5; median 112 AZN, orta 357 AZN).
- Bakı və Gəncə orta şəhər gəlirindən yuxarı olan yeganə şəhərlərdir.

## Qrafiklər
| | |
|---|---|
| ![Aylıq gəlir](reports/figures/01_monthly_revenue.png) | ![Kateqoriyalar](reports/figures/02_category_revenue.png) |
| ![Kanallar](reports/figures/03_channel_comparison.png) | ![Paylanma](reports/figures/04_order_distribution.png) |

## Yekun hesabat
[docs/Yekun_Hesabat.docx](docs/Yekun_Hesabat.docx) faylında bunlar var:
- annotasiya və giriş;
- 13 elmi mənbə əsasında ədəbiyyat icmalı;
- metodologiya, dataset, təmizləmə və NumPy statistikası;
- PostgreSQL sxemi və SQL sorğuların nəticələri;
- qrafiklərin şərhi;
- müqayisəli təhlil: 2024 və 2025, kanallar, regionlar, mövsümilik, endirimlər, seqmentlər;
- Git iş axını və nəticə.

## Git iş axını
- `main` — stabil branch
- `feature/data-cleaning`, `feature/database`, `feature/visualization` — funksional branch-lər, `--no-ff` merge ilə birləşdirilib
- `docs/readme-description` — **merge conflict** nümayişi: README-nin eyni sətri `main` və bu branch-də fərqli dəyişdirildi, konflikt hər iki versiyanı birləşdirməklə əl ilə həll olundu.

```bash
git log --oneline --graph --all
```
