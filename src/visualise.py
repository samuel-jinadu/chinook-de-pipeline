from src.logger import getLogger
import matplotlib.pyplot as plt
from pathlib import Path
from src.discover import get_db
import pandas as pd
from src.config import OUTPUTPATH
from datetime import datetime

logger = getLogger(__name__)


def plot_monthly_revenue(year_month: str = None):
    """
    Reads the SalesSummary table, aggregates total revenue per month,
    and saves a bar chart to the output folder.
    """
    query = """
        SELECT YearMonth, SUM(Revenue) AS TotalRevenue
        FROM SalesSummary
        GROUP BY YearMonth
        ORDER BY YearMonth
    """
    if not year_month == None:
        output_filename = f"monthly_revenue_{year_month}.png"
    else:
        output_filename = f"monthly_revenue.png"

    with get_db() as conn:
        df = pd.read_sql(query, conn)

    if df.empty:
        logger.warning("No data found in SalesSummary – skipping plot.")
        return

    # Ensure YearMonth is a string (already is) and sort
    df["YearMonth"] = df["YearMonth"].astype(str)

    # Plot
    fig, ax = plt.subplots(figsize=(20, 6))
    df.plot(x="YearMonth", y="TotalRevenue", kind="bar", ax=ax, legend=False)

    ax.set_title("Monthly Total Revenue", fontsize=16)
    ax.set_xlabel("Month (YYYY-MM)", fontsize=12)
    ax.set_ylabel("Revenue ($)", fontsize=12)
    ax.tick_params(axis="x", rotation=45)

    # Tight layout to avoid clipping
    plt.tight_layout()

    # Save
    output_path = OUTPUTPATH / output_filename
    plt.savefig(output_path, dpi=150)
    logger.info(f"Revenue plot saved to {output_path}")
    plt.close(fig)
