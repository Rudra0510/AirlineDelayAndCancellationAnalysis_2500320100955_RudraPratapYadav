from pathlib import Path
import pandas as pd
import numpy as np

RAW_DIR = Path("data/raw")
CLEAN_DIR = Path("data/clean")
CLEAN_DIR.mkdir(parents=True, exist_ok=True)

log_entries = []


def record(issue: str, rule_applied: str, rows_affected: int) -> None:
    """Append a data-quality fix record to the audit log."""
    log_entries.append(
        {
            "issue": issue,
            "rule_applied": rule_applied,
            "rows_affected": int(rows_affected),
        }
    )


def clean_airlines() -> pd.DataFrame:
    df = pd.read_csv(RAW_DIR / "airlines_raw.csv", dtype=str)

    # 1. Trim whitespace and standardize casing
    orig = df.copy()
    df["airline_id"] = df["airline_id"].str.strip().str.upper()
    name_map = {
        "indigo": "IndiGo",
        "air india": "Air India",
        "air india express": "Air India Express",
        "akasa air": "Akasa Air",
        "spicejet": "SpiceJet",
        "vistara": "Vistara",
    }
    df["airline_name"] = (
        df["airline_name"].str.strip().str.lower().map(name_map).fillna(df["airline_name"].str.strip().str.title())
    )
    df["carrier_type"] = df["carrier_type"].str.strip().str.lower().map(
        {"low-cost": "Low-Cost", "full-service": "Full-Service"}
    )
    df["hub_city"] = df["hub_city"].str.strip().str.title()

    text_fixed = (df != orig).any(axis=1).sum()
    record(
        "airlines_raw: inconsistent casing/whitespace",
        "Trimmed spaces and standardized airline_name, carrier_type, and hub_city casing.",
        text_fixed,
    )

    # 2. Remove exact duplicate airline_id rows (explicitly logged)
    before = len(df)
    df = df.drop_duplicates(subset=["airline_id"], keep="first").reset_index(drop=True)
    record(
        "airlines_raw: duplicate airline_id",
        "Removed duplicate airline_id rows keeping the first occurrence.",
        before - len(df),
    )

    df.to_csv(CLEAN_DIR / "dim_airline.csv", index=False)
    return df


def clean_airports() -> pd.DataFrame:
    df = pd.read_csv(RAW_DIR / "airports_raw.csv", dtype=str)

    # 1. Trim whitespace and standardize casing
    orig = df.copy()
    df["airport_id"] = df["airport_id"].str.strip().str.upper()
    df["airport_name"] = df["airport_name"].str.strip()
    df["city"] = df["city"].str.strip().str.title()
    df["region"] = df["region"].str.strip().str.title()

    text_fixed = (df != orig).any(axis=1).sum()
    record(
        "airports_raw: inconsistent casing/whitespace",
        "Trimmed spaces and applied Title Case to city and region.",
        text_fixed,
    )

    # 2. Remove duplicate airport_id rows (explicitly logged)
    before = len(df)
    df = df.drop_duplicates(subset=["airport_id"], keep="first").reset_index(drop=True)
    record(
        "airports_raw: duplicate airport_id",
        "Removed duplicate airport_id rows keeping the first occurrence.",
        before - len(df),
    )

    df.to_csv(CLEAN_DIR / "dim_airport.csv", index=False)
    return df


def clean_delay_causes() -> pd.DataFrame:
    df = pd.read_csv(RAW_DIR / "delay_causes_raw.csv", dtype=str)

    # 1. Trim whitespace and standardize casing
    orig = df.copy()
    df["cause_id"] = df["cause_id"].str.strip().str.upper()
    df["cause_name"] = df["cause_name"].str.strip().str.title()
    df["cause_category"] = df["cause_category"].str.strip().str.title()

    text_fixed = (df != orig).any(axis=1).sum()
    record(
        "delay_causes_raw: inconsistent casing/whitespace",
        "Trimmed spaces and applied Title Case to cause_name and cause_category.",
        text_fixed,
    )

    # 2. Remove duplicate cause_id rows (explicitly logged)
    before = len(df)
    df = df.drop_duplicates(subset=["cause_id"], keep="first").reset_index(drop=True)
    record(
        "delay_causes_raw: duplicate cause_id",
        "Removed duplicate cause_id rows keeping the first occurrence.",
        before - len(df),
    )

    # Add 'UNK' lookup row so missing causes imputed on delayed/cancelled flights satisfy FK constraints
    unk_row = pd.DataFrame(
        [{"cause_id": "UNK", "cause_name": "Unknown", "cause_category": "Unknown"}]
    )
    df = pd.concat([df, unk_row], ignore_index=True)

    df.to_csv(CLEAN_DIR / "dim_delay_cause.csv", index=False)
    return df


def clean_flights() -> pd.DataFrame:
    df = pd.read_csv(RAW_DIR / "flights_raw.csv", dtype=str)

    # 1. Deduplicate exact duplicate flight_id rows (explicitly logged)
    before = len(df)
    df = df.drop_duplicates(subset=["flight_id"], keep="first").reset_index(drop=True)
    record(
        "flights_raw: duplicate flight_id",
        "Removed duplicate flight_id rows keeping the first occurrence.",
        before - len(df),
    )

    # 2. Standardize airline_id casing/whitespace
    orig_airline = df["airline_id"].copy()
    df["airline_id"] = df["airline_id"].str.strip().str.upper()
    record(
        "flights_raw: inconsistent airline_id text",
        "Trimmed whitespace and uppercased airline_id values.",
        (df["airline_id"] != orig_airline).sum(),
    )

    # 3. Standardize departure_window casing/whitespace
    orig_win = df["departure_window"].copy()
    df["departure_window"] = df["departure_window"].str.strip().str.title()
    record(
        "flights_raw: inconsistent departure_window text",
        "Trimmed whitespace and applied Title Case to departure_window.",
        (df["departure_window"] != orig_win).sum(),
    )

    # 4. Standardize is_cancelled text flags ('Yes'/'No'/'N'/'Y') to 1/0
    orig_canc = df["is_cancelled"].str.strip()
    non_binary_mask = ~orig_canc.isin(["0", "1"])
    canc_map = {"0": 0, "1": 1, "no": 0, "n": 0, "yes": 1, "y": 1}
    df["is_cancelled"] = orig_canc.str.lower().map(canc_map).astype(int)
    record(
        "flights_raw: non-numeric is_cancelled flags",
        "Mapped text values (Yes/No/Y/N) in is_cancelled to integer 1/0.",
        non_binary_mask.sum(),
    )

    # 5. Standardize flight_date (fix DD-MM-YYYY to YYYY-MM-DD)
    raw_dates = df["flight_date"].str.strip()
    ddmmyyyy_mask = raw_dates.str.match(r"^\d{2}-\d{2}-\d{4}$", na=False)
    parsed_dates = pd.to_datetime(raw_dates, format="mixed", dayfirst=True)
    df["flight_date"] = parsed_dates.dt.strftime("%Y-%m-%d")
    record(
        "flights_raw: inconsistent flight_date format",
        "Converted DD-MM-YYYY dates to ISO format YYYY-MM-DD.",
        ddmmyyyy_mask.sum(),
    )

    # Convert numeric columns safely
    for col in ["scheduled_duration_min", "dep_delay_min", "arr_delay_min", "passengers"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # 6. Fix invalid scheduled_duration_min (valid range: 45 to 300 min)
    invalid_dur = (df["scheduled_duration_min"] < 45) | (df["scheduled_duration_min"] > 300) | df["scheduled_duration_min"].isna()
    valid_route_medians = (
        df.loc[~invalid_dur]
        .groupby(["origin_airport_id", "dest_airport_id"])["scheduled_duration_min"]
        .median()
    )
    overall_dur_median = df.loc[~invalid_dur, "scheduled_duration_min"].median()
    if invalid_dur.any():
        for idx in df.index[invalid_dur]:
            key = (df.at[idx, "origin_airport_id"], df.at[idx, "dest_airport_id"])
            df.at[idx, "scheduled_duration_min"] = valid_route_medians.get(key, overall_dur_median)
    df["scheduled_duration_min"] = df["scheduled_duration_min"].round().astype(int)
    record(
        "flights_raw: invalid scheduled_duration_min",
        "Replaced durations outside 45-300 min with the valid route median.",
        invalid_dur.sum(),
    )

    # 7. Fix invalid arr_delay_min on non-cancelled flights (valid range: -30 to 360 min)
    non_canc = df["is_cancelled"] == 0
    invalid_arr = non_canc & ((df["arr_delay_min"] < -30) | (df["arr_delay_min"] > 360))
    valid_arr_median = df.loc[non_canc & ~invalid_arr & df["arr_delay_min"].notna(), "arr_delay_min"].median()
    df.loc[invalid_arr, "arr_delay_min"] = df.loc[invalid_arr, "dep_delay_min"].fillna(valid_arr_median)
    record(
        "flights_raw: invalid arr_delay_min values",
        "Replaced out-of-range arrival delays (<-30 or >360 min) with dep_delay_min/median.",
        invalid_arr.sum(),
    )

    # 8. Impute missing arr_delay_min on non-cancelled flights
    missing_arr = non_canc & df["arr_delay_min"].isna()
    df.loc[missing_arr, "arr_delay_min"] = df.loc[missing_arr, "dep_delay_min"].fillna(valid_arr_median)
    record(
        "flights_raw: missing arr_delay_min (non-cancelled)",
        "Imputed missing arrival delays on operated flights using dep_delay_min/median.",
        missing_arr.sum(),
    )

    # 9. Fix invalid/negative passengers and missing passengers
    neg_pax = df["passengers"] <= 0
    miss_pax = df["passengers"].isna()
    valid_pax_median = int(round(df.loc[(df["passengers"] > 0) & df["passengers"].notna(), "passengers"].median()))
    df.loc[neg_pax, "passengers"] = valid_pax_median
    record(
        "flights_raw: invalid negative passengers",
        "Replaced non-positive passenger counts with the overall median passenger count.",
        neg_pax.sum(),
    )
    df.loc[miss_pax, "passengers"] = valid_pax_median
    record(
        "flights_raw: missing passengers",
        "Imputed missing passenger counts with the overall median passenger count.",
        miss_pax.sum(),
    )
    df["passengers"] = df["passengers"].round().astype(int)

    # 10. Clean cause_id & impute missing cause_id on delayed (>=15 min) or cancelled flights
    df["cause_id"] = df["cause_id"].fillna("").str.strip().str.upper()
    needs_cause = (df["is_cancelled"] == 1) | ((df["is_cancelled"] == 0) & (df["arr_delay_min"] >= 15))
    missing_cause = needs_cause & (df["cause_id"] == "")
    df.loc[missing_cause, "cause_id"] = "UNK"
    # Ensure on-time flights have empty/NULL cause_id
    df.loc[~needs_cause, "cause_id"] = np.nan
    record(
        "flights_raw: missing cause_id on delayed/cancelled flights",
        "Filled missing cause_id on delayed (>=15 min) or cancelled flights with 'UNK'.",
        missing_cause.sum(),
    )

    # Add analytical helper flag: is_delayed (1 if operated and arr_delay_min >= 15 else 0)
    df["is_delayed"] = ((df["is_cancelled"] == 0) & (df["arr_delay_min"] >= 15)).astype(int)

    # Sort chronologically by flight_date, flight_id
    df = df.sort_values(["flight_date", "flight_id"]).reset_index(drop=True)
    df.to_csv(CLEAN_DIR / "fact_flights.csv", index=False)
    return df


def build_dim_date(flights_df: pd.DataFrame) -> pd.DataFrame:
    dates = pd.date_range(start="2025-01-01", end="2025-12-31", freq="D")
    season_map = {
        1: "Winter", 2: "Winter", 12: "Winter",
        3: "Summer", 4: "Summer", 5: "Summer",
        6: "Monsoon", 7: "Monsoon", 8: "Monsoon", 9: "Monsoon",
        10: "Post-Monsoon", 11: "Post-Monsoon",
    }
    dim_date = pd.DataFrame(
        {
            "flight_date": dates.strftime("%Y-%m-%d"),
            "year": dates.year,
            "quarter": "Q" + dates.quarter.astype(str),
            "month": dates.month,
            "month_name": dates.strftime("%b"),
            "day_of_week": dates.strftime("%A"),
            "is_weekend": (dates.dayofweek >= 5).astype(int),
            "season": dates.month.map(season_map),
        }
    )
    dim_date.to_csv(CLEAN_DIR / "dim_date.csv", index=False)
    return dim_date


def main() -> None:
    clean_airlines()
    clean_airports()
    clean_delay_causes()
    flights = clean_flights()
    build_dim_date(flights)

    log_df = pd.DataFrame(log_entries)
    log_df.to_csv(CLEAN_DIR / "data_quality_log.csv", index=False)
    print("Cleaning complete! Summary of data_quality_log.csv:")
    print(log_df.to_string(index=False))


if __name__ == "__main__":
    main()