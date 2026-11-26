import json
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

# =============================================================================
# ASSUMPTIONS
# =============================================================================
# ASSUMPTION 1: A flight is "On-Time" if it operated (is_cancelled == 0) and
#               arr_delay_min < 15 minutes (standard aviation OTP benchmark).
# ASSUMPTION 2: Average arrival delay is calculated over operated flights only,
#               since cancelled flights have NULL arrival delays.
# ASSUMPTION 3: Total delay minutes sums arrival delay across delayed flights
#               (arr_delay_min >= 15) to measure true passenger time lost.
# ASSUMPTION 4: Problem-area route ranking requires at least 15 flights to
#               avoid small-sample distortion.
# =============================================================================

CLEAN_DIR = Path("data/clean")
REPORTS_DIR = Path("reports")
CHARTS_DIR = REPORTS_DIR / "charts"
CHARTS_DIR.mkdir(parents=True, exist_ok=True)

# Clean colorblind-friendly palette
NAVY = "#1B365D"
TEAL = "#2A9D8F"
AMBER = "#E9A825"
CORAL = "#D9534F"
SLATE = "#6C757D"
LIGHT_BG = "#F8F9FA"

plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "axes.edgecolor": "#CCCCCC",
        "axes.linewidth": 0.8,
        "axes.grid": True,
        "grid.color": "#E5E7EB",
        "grid.linestyle": "--",
        "grid.alpha": 0.7,
    }
)


def load_data() -> pd.DataFrame:
    flights = pd.read_csv(CLEAN_DIR / "fact_flights.csv")
    dim_date = pd.read_csv(CLEAN_DIR / "dim_date.csv")
    dim_airline = pd.read_csv(CLEAN_DIR / "dim_airline.csv")
    dim_airport = pd.read_csv(CLEAN_DIR / "dim_airport.csv")
    dim_cause = pd.read_csv(CLEAN_DIR / "dim_delay_cause.csv")

    df = (
        flights.merge(dim_date, on="flight_date", how="left")
        .merge(dim_airline, on="airline_id", how="left")
        .merge(
            dim_airport.rename(
                columns={
                    "airport_id": "origin_airport_id",
                    "airport_name": "origin_airport_name",
                    "city": "origin_city",
                    "region": "origin_region",
                }
            ),
            on="origin_airport_id",
            how="left",
        )
        .merge(
            dim_airport[["airport_id", "city"]].rename(
                columns={"airport_id": "dest_airport_id", "city": "dest_city"}
            ),
            on="dest_airport_id",
            how="left",
        )
        .merge(dim_cause, on="cause_id", how="left")
    )
    df["route"] = df["origin_airport_id"] + " -> " + df["dest_airport_id"]
    return df


def compute_kpis(df: pd.DataFrame) -> dict:
    total_flights = int(len(df))
    cancelled_flights = int(df["is_cancelled"].sum())
    operated = df[df["is_cancelled"] == 0]
    operated_flights = int(len(operated))
    delayed_flights = int(df["is_delayed"].sum())
    on_time_flights = int(((df["is_cancelled"] == 0) & (df["is_delayed"] == 0)).sum())

    otp_pct = round(100.0 * on_time_flights / total_flights, 2)
    delay_rate_operated_pct = round(100.0 * delayed_flights / operated_flights, 2)
    cancellation_rate_pct = round(100.0 * cancelled_flights / total_flights, 2)

    avg_arr_delay_operated = round(float(operated["arr_delay_min"].mean()), 2)
    avg_arr_delay_delayed = round(
        float(operated.loc[operated["is_delayed"] == 1, "arr_delay_min"].mean()), 2
    )
    total_delay_minutes = round(
        float(operated.loc[operated["is_delayed"] == 1, "arr_delay_min"].sum()), 1
    )

    total_passengers = int(df["passengers"].sum())
    affected_passengers = int(
        df.loc[(df["is_delayed"] == 1) | (df["is_cancelled"] == 1), "passengers"].sum()
    )

    # Airline highlights
    airline_otp = (
        df.groupby("airline_name")
        .apply(lambda g: round(100.0 * ((g["is_cancelled"] == 0) & (g["is_delayed"] == 0)).sum() / len(g), 2), include_groups=False)
        .sort_values(ascending=False)
    )
    best_airline = {"airline": airline_otp.index[0], "otp_pct": float(airline_otp.iloc[0])}
    worst_airline = {"airline": airline_otp.index[-1], "otp_pct": float(airline_otp.iloc[-1])}

    # Worst month by average arrival delay
    monthly_delay = operated.groupby(["month", "month_name"])["arr_delay_min"].mean().round(2)
    worst_m_idx = monthly_delay.idxmax()
    worst_month = {"month": worst_m_idx[1], "avg_arr_delay_min": float(monthly_delay.loc[worst_m_idx])}

    # Worst origin region
    region_delay = operated.groupby("origin_region")["arr_delay_min"].mean().round(2)
    worst_region = {"region": region_delay.idxmax(), "avg_arr_delay_min": float(region_delay.max())}

    # Top delay cause
    cause_counts = df.dropna(subset=["cause_name"]).groupby("cause_name")["flight_id"].count()
    top_cause = {"cause": cause_counts.idxmax(), "affected_flights": int(cause_counts.max())}

    # Worst route (min 15 flights)
    route_stats = (
        df.groupby("route")
        .agg(
            total_flights=("flight_id", "count"),
            avg_arr_delay_min=("arr_delay_min", "mean"),
        )
        .query("total_flights >= 15")
        .sort_values("avg_arr_delay_min", ascending=False)
    )
    worst_route = {
        "route": route_stats.index[0],
        "avg_arr_delay_min": round(float(route_stats.iloc[0]["avg_arr_delay_min"]), 2),
        "total_flights": int(route_stats.iloc[0]["total_flights"]),
    }

    kpis = {
        "total_flights": total_flights,
        "operated_flights": operated_flights,
        "on_time_flights": on_time_flights,
        "delayed_flights": delayed_flights,
        "cancelled_flights": cancelled_flights,
        "otp_pct": otp_pct,
        "delay_rate_operated_pct": delay_rate_operated_pct,
        "cancellation_rate_pct": cancellation_rate_pct,
        "avg_arr_delay_min_operated": avg_arr_delay_operated,
        "avg_arr_delay_min_delayed_only": avg_arr_delay_delayed,
        "total_delay_minutes": total_delay_minutes,
        "total_passengers": total_passengers,
        "affected_passengers": affected_passengers,
        "best_airline_by_otp": best_airline,
        "worst_airline_by_otp": worst_airline,
        "worst_month_by_delay": worst_month,
        "worst_origin_region": worst_region,
        "top_delay_cause": top_cause,
        "worst_route_min_15_flights": worst_route,
    }

    with open(REPORTS_DIR / "kpis.json", "w", encoding="utf-8") as f:
        json.dump(kpis, f, indent=2)
    return kpis


def plot_monthly_trend(df: pd.DataFrame) -> None:
    operated = df[df["is_cancelled"] == 0]
    monthly = (
        df.groupby(["month", "month_name"], as_index=False)
        .agg(
            cancel_rate_pct=("is_cancelled", lambda s: 100.0 * s.mean()),
        )
        .merge(
            operated.groupby("month", as_index=False)["arr_delay_min"].mean(),
            on="month",
        )
        .sort_values("month")
    )

    fig, ax1 = plt.subplots(figsize=(9.5, 4.8))
    fig.patch.set_facecolor("white")
    ax1.set_facecolor(LIGHT_BG)

    bars = ax1.bar(
        monthly["month_name"],
        monthly["arr_delay_min"],
        color=NAVY,
        alpha=0.85,
        width=0.58,
        label="Avg Arrival Delay (min)",
    )
    ax1.set_ylabel("Average Arrival Delay (minutes)", color=NAVY, fontweight="bold")
    ax1.set_xlabel("Month (2025)", fontweight="bold")
    ax1.tick_params(axis="y", labelcolor=NAVY)
    ax1.set_ylim(0, monthly["arr_delay_min"].max() * 1.25)

    for bar in bars:
        h = bar.get_height()
        ax1.text(
            bar.get_x() + bar.get_width() / 2,
            h - 1.1,
            f"{h:.1f}",
            ha="center",
            va="top",
            fontsize=8.3,
            color="white",
            fontweight="bold",
        )

    ax2 = ax1.twinx()
    ax2.grid(False)
    ax2.plot(
        monthly["month_name"],
        monthly["cancel_rate_pct"],
        color=CORAL,
        marker="o",
        linewidth=2.3,
        markersize=6,
        label="Cancellation Rate (%)",
    )
    ax2.set_ylabel("Cancellation Rate (%)", color=CORAL, fontweight="bold")
    ax2.tick_params(axis="y", labelcolor=CORAL)
    ax2.set_ylim(0, monthly["cancel_rate_pct"].max() * 1.35)

    ax1.set_title(
        "Monthly Flight Delay & Cancellation Trend (2025)\nWinter Fog (Jan/Dec) and Monsoon (Jul/Aug) Drive Peak Disruptions",
        fontsize=12,
        fontweight="bold",
        pad=14,
        color="#111827",
    )

    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper center", frameon=True, facecolor="white", ncol=2)

    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "chart1_monthly_trend.png", dpi=180)
    plt.close()


def plot_by_region(df: pd.DataFrame) -> None:
    operated = df[df["is_cancelled"] == 0]
    reg = (
        operated.groupby("origin_region", as_index=False)
        .agg(
            avg_arr_delay=("arr_delay_min", "mean"),
            delay_rate=("is_delayed", lambda s: 100.0 * s.mean()),
            flights=("flight_id", "count"),
        )
        .sort_values("avg_arr_delay", ascending=True)
    )

    fig, ax = plt.subplots(figsize=(8.5, 4.6))
    fig.patch.set_facecolor("white")
    ax.set_facecolor(LIGHT_BG)

    colors = [TEAL if r != reg["origin_region"].iloc[-1] else CORAL for r in reg["origin_region"]]
    bars = ax.barh(reg["origin_region"], reg["avg_arr_delay"], color=colors, height=0.55)

    ax.set_xlabel("Average Arrival Delay (minutes)", fontweight="bold")
    ax.set_ylabel("Origin Region", fontweight="bold")
    ax.set_xlim(0, reg["avg_arr_delay"].max() * 1.60)
    ax.set_title(
        "Average Arrival Delay by Indian Origin Region (Operated Flights)",
        fontsize=12,
        fontweight="bold",
        pad=12,
        color="#111827",
    )

    for bar, (_, row) in zip(bars, reg.iterrows()):
        w = bar.get_width()
        ax.text(
            w + 0.4,
            bar.get_y() + bar.get_height() / 2,
            f"{w:.1f} min  ({row['delay_rate']:.1f}% delayed | n={int(row['flights'])})",
            va="center",
            fontsize=9,
            fontweight="bold",
            color="#1F2937",
        )

    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "chart2_by_region.png", dpi=180)
    plt.close()


def plot_by_category(df: pd.DataFrame) -> None:
    causes = (
        df.dropna(subset=["cause_name"])
        .groupby(["cause_name", "cause_category"], as_index=False)
        .agg(
            affected_flights=("flight_id", "count"),
            total_delay_min=("arr_delay_min", lambda s: s.fillna(0).sum()),
        )
        .sort_values("affected_flights", ascending=True)
    )

    cat_colors = {"Operational": NAVY, "External": AMBER, "Unknown": SLATE}
    colors = [cat_colors.get(c, SLATE) for c in causes["cause_category"]]

    fig, ax = plt.subplots(figsize=(9.0, 4.8))
    fig.patch.set_facecolor("white")
    ax.set_facecolor(LIGHT_BG)

    bars = ax.barh(causes["cause_name"], causes["affected_flights"], color=colors, height=0.58)
    ax.set_xlabel("Affected Flights (Delayed + Cancelled)", fontweight="bold")
    ax.set_ylabel("Disruption Cause", fontweight="bold")
    ax.set_xlim(0, causes["affected_flights"].max() * 1.52)
    ax.set_title(
        "Disrupted Flights by Cause Category (Operational vs. External)",
        fontsize=12,
        fontweight="bold",
        pad=12,
        color="#111827",
    )

    for bar, (_, row) in zip(bars, causes.iterrows()):
        w = bar.get_width()
        ax.text(
            w + 4,
            bar.get_y() + bar.get_height() / 2,
            f"{int(w)} flights ({row['total_delay_min']:,.0f} delay min)",
            va="center",
            fontsize=8.8,
            fontweight="bold",
            color="#1F2937",
        )

    handles = [
        plt.Rectangle((0, 0), 1, 1, color=NAVY, label="Operational"),
        plt.Rectangle((0, 0), 1, 1, color=AMBER, label="External"),
        plt.Rectangle((0, 0), 1, 1, color=SLATE, label="Unknown"),
    ]
    ax.legend(handles=handles, title="Category", loc="lower right", frameon=True, facecolor="white")

    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "chart3_by_delay_cause.png", dpi=180)
    plt.close()


def plot_problem_area(df: pd.DataFrame) -> None:
    operated = df[df["is_cancelled"] == 0]
    routes = (
        operated.groupby("route", as_index=False)
        .agg(
            flights=("flight_id", "count"),
            avg_arr_delay=("arr_delay_min", "mean"),
        )
        .query("flights >= 15")
        .sort_values("avg_arr_delay", ascending=False)
        .head(8)
        .sort_values("avg_arr_delay", ascending=True)
    )

    fig, ax = plt.subplots(figsize=(9.0, 5.0))
    fig.patch.set_facecolor("white")
    ax.set_facecolor(LIGHT_BG)

    bars = ax.barh(routes["route"], routes["avg_arr_delay"], color=CORAL, alpha=0.9, height=0.6)
    ax.set_xlabel("Average Arrival Delay (minutes)", fontweight="bold")
    ax.set_ylabel("Origin -> Destination Route", fontweight="bold")
    ax.set_xlim(0, routes["avg_arr_delay"].max() * 1.25)
    ax.set_title(
        "Problem Area: Top 8 Most Delayed Domestic Routes (Min. 15 Operated Flights)",
        fontsize=12,
        fontweight="bold",
        pad=12,
        color="#111827",
    )

    for bar, (_, row) in zip(bars, routes.iterrows()):
        w = bar.get_width()
        ax.text(
            w + 0.5,
            bar.get_y() + bar.get_height() / 2,
            f"{w:.1f} min  (n={int(row['flights'])})",
            va="center",
            fontsize=9,
            fontweight="bold",
            color="#1F2937",
        )

    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "chart4_problem_area_routes.png", dpi=180)
    plt.close()
    
def main() -> None:
    df = load_data()
    kpis = compute_kpis(df)
    plot_monthly_trend(df)
    plot_by_region(df)
    plot_by_category(df)
    plot_problem_area(df)
    print("KPIs saved to reports/kpis.json:")
    print(json.dumps(kpis, indent=2))
    print("\nCharts saved in reports/charts/:")
    for p in sorted(CHARTS_DIR.glob("*.png")):
        print(" ", p)


if __name__ == "__main__":
    main()