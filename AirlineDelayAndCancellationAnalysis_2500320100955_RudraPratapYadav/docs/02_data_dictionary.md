# Data Dictionary (Step P5) — Airline Delay and Cancellation Analysis

| Table | Column | Type | Description | Example / Rule |
| :--- | :--- | :--- | :--- | :--- |
| `airlines_raw.csv` | `airline_id` | TEXT | Unique 2-character IATA airline code (Primary Key). | `6E`, `AI`; uppercase, trimmed, unique. |
| `airlines_raw.csv` | `airline_name` | TEXT | Official commercial name of the airline. | `IndiGo`, `Air India`; Title Case, trimmed. |
| `airlines_raw.csv` | `carrier_type` | TEXT | Airline operating model category. | `Low-Cost` or `Full-Service`; standardized casing. |
| `airlines_raw.csv` | `hub_city` | TEXT | Primary hub or headquarters city of the airline. | `Gurugram`, `Delhi`; Title Case, trimmed. |
| `airports_raw.csv` | `airport_id` | TEXT | Unique 3-letter IATA airport code (Primary Key). | `DEL`, `BOM`, `BLR`; 3 uppercase letters, unique. |
| `airports_raw.csv` | `airport_name` | TEXT | Official name of the airport. | `Indira Gandhi Intl`; non-null text. |
| `airports_raw.csv` | `city` | TEXT | City served by the airport. | `Delhi`, `Bengaluru`; Title Case, trimmed. |
| `airports_raw.csv` | `region` | TEXT | Geographic region of India for regional rollups. | `North`, `West`, `South`, `East`; Title Case, trimmed. |
| `delay_causes_raw.csv` | `cause_id` | TEXT | Unique 3-letter delay/cancellation cause code (Primary Key). | `WTH`, `CAR`, `ATC`, `LAC`, `SEC` (plus `UNK` added in cleaning). |
| `delay_causes_raw.csv` | `cause_name` | TEXT | Descriptive name of the disruption cause. | `Weather`, `Air Traffic Control`; Title Case, trimmed. |
| `delay_causes_raw.csv` | `cause_category` | TEXT | High-level grouping of the cause type. | `External` or `Operational`; Title Case. |
| `flights_raw.csv` | `flight_id` | TEXT | Unique identifier for each scheduled flight (Primary Key). | `FL0001`–`FL2400`; must be unique (deduplicate in P6). |
| `flights_raw.csv` | `flight_date` | DATE | Scheduled calendar date of the flight. | `2025-01-15`; standardize `DD-MM-YYYY` to `YYYY-MM-DD`. |
| `flights_raw.csv` | `airline_id` | TEXT | Foreign key linking to `airlines_raw.airline_id`. | `6E`, `SG`; uppercase, trimmed, must exist in `dim_airline`. |
| `flights_raw.csv` | `origin_airport_id` | TEXT | Foreign key linking to departure `airports_raw.airport_id`. | `DEL`, `BOM`; 3 uppercase letters, not equal to destination. |
| `flights_raw.csv` | `dest_airport_id` | TEXT | Foreign key linking to arrival `airports_raw.airport_id`. | `BLR`, `HYD`; 3 uppercase letters, `dest != origin`. |
| `flights_raw.csv` | `departure_window` | TEXT | Scheduled time-of-day departure bucket. | `Morning`, `Afternoon`, `Evening`, `Night`; Title Case, trimmed. |
| `flights_raw.csv` | `scheduled_duration_min` | INTEGER | Planned flight duration in minutes. | `135`; valid range `45`–`300` min (impute invalid with route median). |
| `flights_raw.csv` | `dep_delay_min` | FLOAT | Departure delay in minutes (negative = early). | `18`, `-4`; blank/NULL when `is_cancelled = 1`. |
| `flights_raw.csv` | `arr_delay_min` | FLOAT | Arrival delay in minutes (`>= 15` = delayed). | `22`, `-5`; valid range `-30`–`360` min; NULL when cancelled. |
| `flights_raw.csv` | `is_cancelled` | INTEGER | Flag showing whether the flight was cancelled. | `0` (operated) or `1` (cancelled); map `Yes`/`No`/`N` to `1`/`0`. |
| `flights_raw.csv` | `cause_id` | TEXT | Foreign key linking to `delay_causes_raw.cause_id`. | `WTH`, `ATC`; NULL for on-time flights, `UNK` if missing on delayed/cancelled. |
| `flights_raw.csv` | `passengers` | INTEGER | Number of booked passengers on the flight. | `164`; valid range `1`–`300` (impute missing/negative with median). |
