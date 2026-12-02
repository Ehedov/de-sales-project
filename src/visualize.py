"""Qrafiklər: SQL nəticələri və təmiz datadan 4 qrafik (reports/figures/*.png)."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import numpy as np
import pandas as pd

from config import CLEAN_FILE, FIGURES_DIR, REPORTS_DIR

SQL_RES = REPORTS_DIR / "sql_results"
BLUE, ORANGE = "#257de0", "#f47230"
TEXT, MUTED, GRID = "#191919", "#666666", "#e6e6e6"

plt.rcParams.update({
    "figure.dpi": 120, "savefig.dpi": 150, "font.size": 10,
    "axes.edgecolor": GRID, "axes.labelcolor": MUTED, "axes.titlecolor": TEXT,
    "axes.titleweight": "bold", "axes.titlelocation": "left", "axes.titlesize": 12,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8,
    "xtick.color": MUTED, "ytick.color": MUTED, "axes.axisbelow": True,
})
azn = mtick.FuncFormatter(lambda v, _: f"{v / 1000:,.0f}K")


def save(fig, name):
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / name, bbox_inches="tight")
    plt.close(fig)
    print(f"[viz] {name}")


def monthly_revenue():
    df = pd.read_csv(SQL_RES / "Q2.csv", parse_dates=["month"])
    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.plot(df.month, df.revenue, color=BLUE, lw=2, marker="o", ms=4)
    ax.yaxis.set_major_formatter(azn)
    ax.grid(axis="x", visible=False)
    top = df.loc[df.revenue.idxmax()]
    ax.annotate(f"Pik: {top.month:%b %Y}\n{top.revenue / 1000:,.0f}K AZN",
                (top.month, top.revenue), xytext=(-90, -10), textcoords="offset points",
                color=TEXT, fontsize=9, arrowprops=dict(arrowstyle="-", color=MUTED))
    ax.set_title("Aylıq gəlir dinamikası, 2024–2025 (AZN)")
    ax.set_ylabel("Gəlir, AZN")
    save(fig, "01_monthly_revenue.png")


def category_revenue():
    df = pd.read_csv(SQL_RES / "Q1.csv").sort_values("revenue")
    fig, ax = plt.subplots(figsize=(9, 4.5))
    bars = ax.barh(df.category, df.revenue, color=BLUE, height=0.6)
    ax.xaxis.set_major_formatter(azn)
    ax.grid(axis="y", visible=False)
    for b, pct in zip(bars, df.revenue_share_pct):
        ax.text(b.get_width(), b.get_y() + b.get_height() / 2, f"  {pct:.1f}%",
                va="center", color=TEXT, fontsize=9)
    ax.set_title("Kateqoriyalar üzrə ümumi gəlir və pay")
    ax.set_xlabel("Gəlir, AZN")
    save(fig, "02_category_revenue.png")


def channel_comparison():
    df = pd.read_csv(SQL_RES / "Q4.csv")
    pv = df.pivot(index="year", columns="channel", values="revenue")
    x = np.arange(len(pv.index))
    w = 0.36
    fig, ax = plt.subplots(figsize=(8, 4.5))
    for i, (ch, color) in enumerate(zip(["Mağaza", "Onlayn"], [BLUE, ORANGE])):
        bars = ax.bar(x + (i - 0.5) * (w + 0.02), pv[ch], w, color=color, label=ch)
        ax.bar_label(bars, labels=[f"{v / 1e6:.2f}M" for v in pv[ch]], padding=3,
                     color=TEXT, fontsize=9)
    ax.set_xticks(x, pv.index.astype(str))
    ax.yaxis.set_major_formatter(azn)
    ax.grid(axis="x", visible=False)
    ax.set_ylim(0, pv.to_numpy().max() * 1.12)
    ax.legend(frameon=False, ncol=2, loc="upper center", bbox_to_anchor=(0.5, -0.08))
    ax.set_title("Satış kanallarının müqayisəsi: illik gəlir (AZN)")
    ax.set_ylabel("Gəlir, AZN")
    save(fig, "03_channel_comparison.png")


def order_distribution():
    df = pd.read_csv(CLEAN_FILE)
    x = df.total_amount.to_numpy()
    bins = np.logspace(np.log10(x.min()), np.log10(x.max()), 40)
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.hist(x, bins=bins, color=BLUE, edgecolor="white", linewidth=1)
    ax.set_xscale("log")
    ax.xaxis.set_major_formatter(mtick.FuncFormatter(lambda v, _: f"{v:,.0f}"))
    med = np.median(x)
    ax.axvline(med, color=TEXT, lw=1, ls="--")
    ax.text(med, ax.get_ylim()[1] * 0.95, f"  median = {med:,.0f} AZN", color=TEXT, fontsize=9)
    ax.grid(axis="x", visible=False)
    ax.set_title("Sifariş məbləğlərinin paylanması (loqarifmik şkala)")
    ax.set_xlabel("Sifariş məbləği, AZN")
    ax.set_ylabel("Sifariş sayı")
    save(fig, "04_order_distribution.png")


def main():
    monthly_revenue()
    category_revenue()
    channel_comparison()
    order_distribution()


if __name__ == "__main__":
    main()
