-- Enable foreign key enforcement in SQLite
PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS fact_flights;
DROP TABLE IF EXISTS dim_delay_cause;
DROP TABLE IF EXISTS dim_airport;
DROP TABLE IF EXISTS dim_airline;
DROP TABLE IF EXISTS dim_date;

-- ==========================================
-- 1. Dimension: Date
-- ==========================================
CREATE TABLE dim_date (
    flight_date TEXT PRIMARY KEY, -- ISO YYYY-MM-DD
    year        INTEGER NOT NULL CHECK (year BETWEEN 2000 AND 2100),
    quarter     TEXT    NOT NULL CHECK (quarter IN ('Q1', 'Q2', 'Q3', 'Q4')),
    month       INTEGER NOT NULL CHECK (month BETWEEN 1 AND 12),
    month_name  TEXT    NOT NULL,
    day_of_week TEXT    NOT NULL,
    is_weekend  INTEGER NOT NULL CHECK (is_weekend IN (0, 1)),
    season      TEXT    NOT NULL CHECK (season IN ('Winter', 'Summer', 'Monsoon', 'Post-Monsoon'))
);

-- ==========================================
-- 2. Dimension: Airline
-- ==========================================
CREATE TABLE dim_airline (
    airline_id   TEXT PRIMARY KEY,
    airline_name TEXT NOT NULL,
    carrier_type TEXT NOT NULL CHECK (carrier_type IN ('Low-Cost', 'Full-Service')),
    hub_city     TEXT NOT NULL
);

-- ==========================================
-- 3. Dimension: Airport (role-playing: Origin & Destination)
-- ==========================================
CREATE TABLE dim_airport (
    airport_id   TEXT PRIMARY KEY CHECK (length(airport_id) = 3),
    airport_name TEXT NOT NULL,
    city         TEXT NOT NULL,
    region       TEXT NOT NULL CHECK (region IN ('North', 'South', 'East', 'West'))
);

-- ==========================================
-- 4. Dimension: Delay Cause
-- ==========================================
CREATE TABLE dim_delay_cause (
    cause_id       TEXT PRIMARY KEY CHECK (length(cause_id) = 3),
    cause_name     TEXT NOT NULL,
    cause_category TEXT NOT NULL CHECK (cause_category IN ('External', 'Operational', 'Unknown'))
);

-- ==========================================
-- 5. Fact Table: Flights
-- ==========================================
CREATE TABLE fact_flights (
    flight_id              TEXT    PRIMARY KEY,
    flight_date            TEXT    NOT NULL,
    airline_id             TEXT    NOT NULL,
    origin_airport_id      TEXT    NOT NULL,
    dest_airport_id        TEXT    NOT NULL,
    departure_window       TEXT    NOT NULL CHECK (departure_window IN ('Morning', 'Afternoon', 'Evening', 'Night')),
    scheduled_duration_min INTEGER NOT NULL CHECK (scheduled_duration_min BETWEEN 45 AND 300),
    dep_delay_min          REAL    CHECK (dep_delay_min IS NULL OR dep_delay_min BETWEEN -60 AND 600),
    arr_delay_min          REAL    CHECK (arr_delay_min IS NULL OR arr_delay_min BETWEEN -30 AND 360),
    is_cancelled           INTEGER NOT NULL CHECK (is_cancelled IN (0, 1)),
    cause_id               TEXT,
    passengers             INTEGER NOT NULL CHECK (passengers BETWEEN 1 AND 300),
    is_delayed             INTEGER NOT NULL CHECK (is_delayed IN (0, 1)),

    -- Business-rule table constraints
    CHECK (origin_airport_id <> dest_airport_id),
    CHECK ((is_cancelled = 1 AND dep_delay_min IS NULL AND arr_delay_min IS NULL) OR (is_cancelled = 0)),

    -- Foreign keys
    FOREIGN KEY (flight_date)       REFERENCES dim_date(flight_date),
    FOREIGN KEY (airline_id)        REFERENCES dim_airline(airline_id),
    FOREIGN KEY (origin_airport_id) REFERENCES dim_airport(airport_id),
    FOREIGN KEY (dest_airport_id)   REFERENCES dim_airport(airport_id),
    FOREIGN KEY (cause_id)          REFERENCES dim_delay_cause(cause_id)
);

-- Helpful indexes for analytical queries
CREATE INDEX idx_flights_date    ON fact_flights(flight_date);
CREATE INDEX idx_flights_airline ON fact_flights(airline_id);
CREATE INDEX idx_flights_origin  ON fact_flights(origin_airport_id);
CREATE INDEX idx_flights_cause   ON fact_flights(cause_id);