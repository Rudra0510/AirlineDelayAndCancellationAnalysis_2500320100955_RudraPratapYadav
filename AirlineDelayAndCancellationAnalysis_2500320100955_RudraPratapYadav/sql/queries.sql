SELECT
    a.airline_id,
    a.airline_name,
    a.carrier_type,
    COUNT(*) AS total_flights,
    SUM(CASE WHEN f.is_cancelled = 0 AND f.is_delayed = 0 THEN 1 ELSE 0 END) AS on_time_flights,
    ROUND(100.0 * SUM(CASE WHEN f.is_cancelled = 0 AND f.is_delayed = 0 THEN 1 ELSE 0 END) / COUNT(*), 2) AS otp_pct,
    ROUND(100.0 * SUM(f.is_cancelled) / COUNT(*), 2) AS cancel_rate_pct,
    ROUND(AVG(CASE WHEN f.is_cancelled = 0 THEN f.arr_delay_min END), 2) AS avg_arr_delay_min
FROM fact_flights f
JOIN dim_airline a ON f.airline_id = a.airline_id
GROUP BY a.airline_id, a.airline_name, a.carrier_type
ORDER BY otp_pct DESC;

-- QUERY: q2_monthly_trend_mom
-- Business Question 2: Monthly delay & cancellation trends with Month-over-Month change (LAG window function).
-- ORACLE DIFF: LAG() OVER (ORDER BY ...) syntax is identical in Oracle 11g+; replace 100.0 * with 100 * if preferred.
WITH monthly AS (
    SELECT
        d.month,
        d.month_name,
        d.season,
        COUNT(*) AS total_flights,
        ROUND(AVG(CASE WHEN f.is_cancelled = 0 THEN f.arr_delay_min END), 2) AS avg_arr_delay_min,
        ROUND(100.0 * SUM(f.is_delayed) / NULLIF(SUM(CASE WHEN f.is_cancelled = 0 THEN 1 ELSE 0 END), 0), 2) AS delay_rate_pct,
        ROUND(100.0 * SUM(f.is_cancelled) / COUNT(*), 2) AS cancel_rate_pct
    FROM fact_flights f
    JOIN dim_date d ON f.flight_date = d.flight_date
    GROUP BY d.month, d.month_name, d.season
)
SELECT
    month,
    month_name,
    season,
    total_flights,
    avg_arr_delay_min,
    ROUND(avg_arr_delay_min - LAG(avg_arr_delay_min) OVER (ORDER BY month), 2) AS mom_delay_change_min,
    delay_rate_pct,
    cancel_rate_pct
FROM monthly
ORDER BY month;

-- QUERY: q3_region_performance
-- Business Question 3a: How do delays and cancellations compare across Indian origin regions?
-- ORACLE DIFF: Identical ANSI SQL in Oracle (just optional 100.0 -> 100).
SELECT
    ap.region AS origin_region,
    COUNT(*) AS total_flights,
    SUM(f.is_delayed) AS delayed_flights,
    SUM(f.is_cancelled) AS cancelled_flights,
    ROUND(100.0 * SUM(f.is_delayed) / NULLIF(SUM(CASE WHEN f.is_cancelled = 0 THEN 1 ELSE 0 END), 0), 2) AS delay_rate_pct,
    ROUND(100.0 * SUM(f.is_cancelled) / COUNT(*), 2) AS cancel_rate_pct,
    ROUND(AVG(CASE WHEN f.is_cancelled = 0 THEN f.arr_delay_min END), 2) AS avg_arr_delay_min
FROM fact_flights f
JOIN dim_airport ap ON f.origin_airport_id = ap.airport_id
GROUP BY ap.region
ORDER BY avg_arr_delay_min DESC;

-- QUERY: q4_top_delayed_routes
-- Business Question 3b: Which top 10 origin-destination routes have the worst average arrival delays?
-- ORACLE DIFF: Replace "LIMIT 10" with "FETCH FIRST 10 ROWS ONLY" (Oracle 12c+) or wrap in ROWNUM <= 10.
SELECT
    f.origin_airport_id || ' -> ' || f.dest_airport_id AS route_code,
    orig.city || ' to ' || dest.city AS route_cities,
    orig.region AS origin_region,
    COUNT(*) AS total_flights,
    SUM(f.is_delayed) AS delayed_flights,
    ROUND(AVG(CASE WHEN f.is_cancelled = 0 THEN f.arr_delay_min END), 2) AS avg_arr_delay_min,
    ROUND(100.0 * SUM(f.is_cancelled) / COUNT(*), 2) AS cancel_rate_pct
FROM fact_flights f
JOIN dim_airport orig ON f.origin_airport_id = orig.airport_id
JOIN dim_airport dest ON f.dest_airport_id = dest.airport_id
GROUP BY f.origin_airport_id, f.dest_airport_id, orig.city, dest.city, orig.region
HAVING COUNT(*) >= 15
ORDER BY avg_arr_delay_min DESC
LIMIT 10;

-- QUERY: q5_delay_causes
-- Business Question 4: Which delay and cancellation causes account for the most disruptions and lost minutes?
-- ORACLE DIFF: Identical ANSI SQL in Oracle; SUM(COALESCE(...)) works in both SQLite and Oracle.
SELECT
    c.cause_id,
    c.cause_name,
    c.cause_category,
    COUNT(*) AS affected_flights,
    SUM(f.is_delayed) AS delayed_flights,
    SUM(f.is_cancelled) AS cancelled_flights,
    ROUND(SUM(CASE WHEN f.is_delayed = 1 THEN COALESCE(f.arr_delay_min, 0) ELSE 0 END), 1) AS total_delay_minutes,
    ROUND(AVG(CASE WHEN f.is_delayed = 1 THEN f.arr_delay_min END), 2) AS avg_delay_when_delayed_min
FROM fact_flights f
JOIN dim_delay_cause c ON f.cause_id = c.cause_id
GROUP BY c.cause_id, c.cause_name, c.cause_category
ORDER BY affected_flights DESC;

-- QUERY: q6_departure_window
-- Business Question 5: How does scheduled departure window affect delay duration and cancellations?
-- ORACLE DIFF: Identical ANSI SQL in Oracle (CASE in ORDER BY is supported in both SQLite and Oracle).
SELECT
    f.departure_window,
    COUNT(*) AS total_flights,
    SUM(f.is_delayed) AS delayed_flights,
    SUM(f.is_cancelled) AS cancelled_flights,
    ROUND(100.0 * SUM(f.is_delayed) / NULLIF(SUM(CASE WHEN f.is_cancelled = 0 THEN 1 ELSE 0 END), 0), 2) AS delay_rate_pct,
    ROUND(100.0 * SUM(f.is_cancelled) / COUNT(*), 2) AS cancel_rate_pct,
    ROUND(AVG(CASE WHEN f.is_cancelled = 0 THEN f.arr_delay_min END), 2) AS avg_arr_delay_min
FROM fact_flights f
GROUP BY f.departure_window
ORDER BY CASE f.departure_window
    WHEN 'Morning'   THEN 1
    WHEN 'Afternoon' THEN 2
    WHEN 'Evening'   THEN 3
    WHEN 'Night'     THEN 4
    ELSE 5
END;

-- QUERY: q7_delay_severity_buckets
-- Business Question 6 (Severity Breakdown): Categorize all flights into delay severity tiers using CASE.
-- ORACLE DIFF: In Oracle, GROUP BY cannot use column alias "severity_tier"; repeat the CASE expression or use a CTE (as done here) so it works identically in both SQLite and Oracle.
WITH categorized AS (
    SELECT
        flight_id,
        passengers,
        arr_delay_min,
        CASE
            WHEN is_cancelled = 1     THEN 'Cancelled'
            WHEN arr_delay_min < 15   THEN 'On-Time (<15m)'
            WHEN arr_delay_min < 45   THEN 'Minor Delay (15-44m)'
            WHEN arr_delay_min < 90   THEN 'Moderate Delay (45-89m)'
            ELSE 'Severe Delay (90+m)'
        END AS severity_tier,
        CASE
            WHEN is_cancelled = 1     THEN 5
            WHEN arr_delay_min < 15   THEN 1
            WHEN arr_delay_min < 45   THEN 2
            WHEN arr_delay_min < 90   THEN 3
            ELSE 4
        END AS tier_order
    FROM fact_flights
)
SELECT
    severity_tier,
    COUNT(*) AS flight_count,
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM fact_flights), 2) AS pct_of_flights,
    SUM(passengers) AS total_passengers,
    ROUND(AVG(arr_delay_min), 2) AS avg_arr_delay_min
FROM categorized
GROUP BY severity_tier, tier_order
ORDER BY tier_order;
