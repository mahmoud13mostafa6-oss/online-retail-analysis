"""
Step 3 - draw the dashboard.

Reads the CSV files that step 2 wrote to results/ and builds one picture
with four panels, saved to images/dashboard.png.

Run it from the project root:   python scripts/03_dashboard.py
"""

import os

import matplotlib.pyplot as plt
import pandas as pd

RESULTS_DIR = "results"
OUT_PATH = "images/dashboard.png"

INK = "#1f2d3d"
ACCENT = "#0f766e"
ACCENT_2 = "#f59e0b"
GRID = "#e5e7eb"


def load(name):
    return pd.read_csv(os.path.join(RESULTS_DIR, f"{name}.csv"))


def style(ax, title):
    ax.set_title(title, loc="left", fontsize=12, color=INK, pad=10, fontweight="bold")
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(colors=INK, labelsize=9, length=0)


def main():
    os.makedirs("images", exist_ok=True)
    monthly = load("01_monthly_revenue")
    products = load("02_top_products")
    segments = load("04_customer_segments")
    cancels = load("05_cancellations")

    fig, axes = plt.subplots(2, 2, figsize=(13, 9))
    fig.patch.set_facecolor("white")

    # Panel 1 - revenue by month
    ax = axes[0][0]
    colors = [ACCENT_2 if m == "2011-12" else ACCENT for m in monthly["month"]]
    ax.bar(monthly["month"], monthly["revenue"] / 1000, color=colors, width=0.7)
    style(ax, "Revenue by month (thousand GBP)")
    ax.set_xticks(range(len(monthly)))
    ax.set_xticklabels(monthly["month"], rotation=45, ha="right")
    ax.annotate("December 2011 is\npartial (to 9 Dec)", xy=(11, monthly["revenue"].iloc[-1] / 1000 + 20),
                xytext=(8.0, 1250), fontsize=8, color=ACCENT_2,
                arrowprops=dict(arrowstyle="->", color=ACCENT_2, lw=1))

    # Panel 2 - top products
    ax = axes[0][1]
    top = products.sort_values("revenue")
    labels = [d.title() for d in top["description"]]
    ax.barh(labels, top["revenue"] / 1000, color=ACCENT, height=0.65)
    style(ax, "Top 10 products by revenue (thousand GBP)")
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.tick_params(axis="y", labelsize=8)
    # The second biggest "product" is a single order that was cancelled the same morning.
    ax.annotate("one order, cancelled\n12 min later", xy=(168, 8.1), xytext=(112, 6.5),
                fontsize=8, color=ACCENT_2,
                arrowprops=dict(arrowstyle="->", color=ACCENT_2, lw=1))

    # Panel 3 - customers vs revenue by segment
    ax = axes[1][0]
    order = ["1 order", "2-4 orders", "5-10 orders", "11+ orders"]
    seg = segments.set_index("segment").loc[order]
    x = range(len(order))
    ax.bar([i - 0.2 for i in x], seg["pct_of_customers"], width=0.4, color="#94a3b8", label="% of customers")
    ax.bar([i + 0.2 for i in x], seg["pct_of_revenue"], width=0.4, color=ACCENT, label="% of revenue")
    style(ax, "Repeat customers carry the revenue")
    ax.set_xticks(list(x))
    ax.set_xticklabels(order)
    ax.legend(frameon=False, fontsize=9)
    ax.set_ylabel("% (identified customers only)", fontsize=9, color=INK)

    # Panel 4 - cancellation rate
    ax = axes[1][1]
    colors = [ACCENT_2 if m == "2011-12" else "#b91c1c" for m in cancels["month"]]
    ax.bar(cancels["month"], cancels["pct_of_sales"], color=colors, width=0.7)
    style(ax, "Cancelled value as % of that month's sales")
    ax.set_xticks(range(len(cancels)))
    ax.set_xticklabels(cancels["month"], rotation=45, ha="right")
    ax.set_ylim(0, 38)
    ax.annotate("one 168k order\ncancelled 12 min later", xy=(10.9, 27), xytext=(4.2, 25),
                fontsize=8, color=ACCENT_2,
                arrowprops=dict(arrowstyle="->", color=ACCENT_2, lw=1))

    fig.suptitle("Online Retail 2010-2011: revenue, products, customers and cancellations",
                 x=0.06, y=0.98, ha="left", fontsize=15, color=INK, fontweight="bold")
    fig.text(0.06, 0.945, "Source: UCI Machine Learning Repository, Online Retail dataset (541,909 rows, 1 Dec 2010 - 9 Dec 2011)",
             fontsize=9, color="#64748b")
    fig.tight_layout(rect=(0, 0, 1, 0.93))

    fig.savefig(OUT_PATH, dpi=150, facecolor="white")
    print(f"Saved {OUT_PATH}")


if __name__ == "__main__":
    main()
