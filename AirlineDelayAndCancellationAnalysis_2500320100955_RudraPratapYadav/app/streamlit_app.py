from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st

st.set_page_config(
    page_title="Airline Delay & Cancellation Dashboard",
    page_icon="✈️",
    layout="wide",
)

CLEAN_DIR = Path("data/clean")
NAVY = "#1B365D"
TEAL = "#2A9D8F"
CORAL = "#D9534F"
AMBER = "#E9A825"


@st.cache_data
def load_flight_data() -> pd.DataFrame:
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
                    "city": "origin_city",
                    "region": "origin_region",
                }
            )[["origin_airport_id", "origin_city", "origin_region"]],
            on="origin_airport_id",
            how="left",
        )
        .merge(dim_cause, on="cause_id", how="left")
    )
    return df


def main() -> None:
    st.title("Airline Delay & Cancellation Analysis (India Domestic — 2025)")
    st.markdown("Filter flights by airline, origin region, season, and departure window to explore live KPIs and disruption trends.")

    df = load_flight_data()

    # =========================================================================
    # Sidebar Filters
    # =========================================================================
    st.sidebar.header("Filter Flights")

    airlines = sorted(df["airline_name"].dropna().unique().tolist())
    selected_airlines = st.sidebar.multiselect("Airline", airlines, default=airlines)

    regions = sorted(df["origin_region"].dropna().unique().tolist())
    selected_regions = st.sidebar.multiselect("Origin Region", regions, default=regions)

    seasons = ["Winter", "Summer", "Monsoon", "Post-Monsoon"]
    selected_seasons = st.sidebar.multiselect("Season", seasons, default=seasons)

    windows = ["Morning", "Afternoon", "Evening", "Night"]
    selected_windows = st.sidebar.multiselect("Departure Window", windows, default=windows)

    filtered = df[
        df["airline_name"].isin(selected_airlines)
        & df["origin_region"].isin(selected_regions)
        & df["season"].isin(selected_seasons)
        & df["departure_window"].isin(selected_windows)
    ]

    if filtered.empty:
        st.warning("No flights match the current filter selection. Please select at least one option in each filter.")
        st.caption("Data Source: Synthetic Indian Domestic Flight Dataset (2025) — data/clean/fact_flights.csv")
        return

    operated = filtered[filtered["is_cancelled"] == 0]
    total_flights = len(filtered)
    on_time_flights = int(((filtered["is_cancelled"] == 0) & (filtered["is_delayed"] == 0)).sum())
    otp_pct = 100.0 * on_time_flights / total_flights
    cancel_rate_pct = 100.0 * filtered["is_cancelled"].mean()
    avg_arr_delay = operated["arr_delay_min"].mean() if not operated.empty else 0.0

    # =========================================================================
    # 4 KPI Tiles
    # =========================================================================
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Flights", f"{total_flights:,}", f"{len(operated):,} operated")
    col2.metric("On-Time Performance (OTP)", f"{otp_pct:.2f}%", f"{on_time_flights:,} on-time")
    col3.metric("Avg Arrival Delay", f"{avg_arr_delay:.2f} min", "Operated flights")
    col4.metric("Cancellation Rate", f"{cancel_rate_pct:.2f}%", f"{int(filtered['is_cancelled'].sum()):,} cancelled")

    # =========================================================================
    # 3 Interactive Charts
    # =========================================================================
    row1_left, row1_right = st.columns(2)

    # Chart 1: Monthly Arrival Delay Trend
    with row1_left:
        st.subheader("1. Monthly Average Arrival Delay")
        monthly = (
            operated.groupby(["month", "month_name"], as_index=False)["arr_delay_min"]
            .mean()
            .sort_values("month")
        )
        fig1, ax1 = plt.subplots(figsize=(6.2, 3.6))
        ax1.plot(monthly["month_name"], monthly["arr_delay_min"], color=NAVY, marker="o", linewidth=2.2)
        ax1.fill_between(monthly["month_name"], monthly["arr_delay_min"], alpha=0.12, color=NAVY)
        ax1.set_xlabel("Month")
        ax1.set_ylabel("Avg Arrival Delay (min)")
        ax1.grid(axis="y", linestyle="--", alpha=0.5)
        plt.tight_layout()
        st.pyplot(fig1)
        plt.close(fig1)

    # Chart 2: Airline On-Time Performance (%)
    with row1_right:
        st.subheader("2. On-Time Performance (%) by Airline")
        airline_otp = (
            filtered.groupby("airline_name", as_index=False)
            .apply(
                lambda g: pd.Series(
                    {"otp_pct": 100.0 * ((g["is_cancelled"] == 0) & (g["is_delayed"] == 0)).sum() / len(g)}
                ),
                include_groups=False,
            )
            .sort_values("otp_pct", ascending=True)
        )
        fig2, ax2 = plt.subplots(figsize=(6.2, 3.6))
        ax2.barh(airline_otp["airline_name"], airline_otp["otp_pct"], color=TEAL, height=0.55)
        ax2.set_xlim(0, 100)
        ax2.set_xlabel("On-Time Performance (%)")
        ax2.grid(axis="x", linestyle="--", alpha=0.5)
        for idx, (_, r) in enumerate(airline_otp.iterrows()):
            ax2.text(r["otp_pct"] + 1.2, idx, f"{r['otp_pct']:.1f}%", va="center", fontsize=8.5, fontweight="bold")
        plt.tight_layout()
        st.pyplot(fig2)
        plt.close(fig2)

    # Chart 3: Disrupted Flights by Delay Cause
    st.subheader("3. Disrupted Flights by Cause")
    causes = (
        filtered.dropna(subset=["cause_name"])
        .groupby("cause_name", as_index=False)["flight_id"]
        .count()
        .rename(columns={"flight_id": "affected_flights"})
        .sort_values("affected_flights", ascending=True)
    )
    if causes.empty:
        st.info("No delayed or cancelled flights in the selected slice.")
    else:
        fig3, ax3 = plt.subplots(figsize=(10.5, 3.6))
        colors = [CORAL if i == len(causes) - 1 else AMBER for i in range(len(causes))]
        ax3.barh(causes["cause_name"], causes["affected_flights"], color=colors, height=0.55)
        ax3.set_xlim(0, causes["affected_flights"].max() * 1.18)
        ax3.set_xlabel("Affected Flights (Delayed + Cancelled)")
        ax3.grid(axis="x", linestyle="--", alpha=0.5)
        for idx, (_, r) in enumerate(causes.iterrows()):
            ax3.text(r["affected_flights"] + 1.5, idx, f"{int(r['affected_flights'])}", va="center", fontsize=9, fontweight="bold")
        plt.tight_layout()
        st.pyplot(fig3)
        plt.close(fig3)

    # Data source caption
    st.caption(
        "Data Source: Synthetic Indian Domestic Flight Dataset (2025) — "
        "data/clean/fact_flights.csv joined with dim_date, dim_airline, dim_airport, and dim_delay_cause."
    )


if __name__ == "__main__":
    main()