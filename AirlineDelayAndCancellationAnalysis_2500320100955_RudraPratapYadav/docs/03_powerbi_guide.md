# Power BI Model, DAX Measures & 3-Page Report Guide (Steps P12–P13)

## 1. Load Data & Build Star Schema (Step P12)
1. Open **Power BI Desktop** -> **Home** -> **Get data** -> **Text/CSV**.
2. Import all 5 cleaned CSVs from `data/clean/`: `fact_flights.csv`, `dim_date.csv`, `dim_airline.csv`, `dim_airport.csv`, and `dim_delay_cause.csv`.
3. In **Model view**, create One-to-Many (`1:*`, Single cross-filter) relationships from each dimension to `fact_flights`:
   * `dim_date[flight_date]` -> `fact_flights[flight_date]`
   * `dim_airline[airline_id]` -> `fact_flights[airline_id]`
   * `dim_airport[airport_id]` -> `fact_flights[origin_airport_id]` (Active)
   * `dim_airport[airport_id]` -> `fact_flights[dest_airport_id]` (Inactive, optional)
   * `dim_delay_cause[cause_id]` -> `fact_flights[cause_id]`
4. In **Table view**, select `dim_date` -> **Table tools** -> **Mark as date table** -> choose `flight_date`.
5. Select `dim_date[month_name]` -> **Column tools** -> **Sort by column** -> select `month`.

## 2. DAX Measures
```dax
Total Flights = COUNTROWS(fact_flights)
Operated Flights = CALCULATE(COUNTROWS(fact_flights), fact_flights[is_cancelled] = 0)
On-Time Flights = CALCULATE(COUNTROWS(fact_flights), fact_flights[is_cancelled] = 0, fact_flights[is_delayed] = 0)
OTP % = DIVIDE([On-Time Flights], [Total Flights], 0)
Cancelled Flights = SUM(fact_flights[is_cancelled])
Cancellation Rate % = DIVIDE([Cancelled Flights], [Total Flights], 0)
Delayed Flights = SUM(fact_flights[is_delayed])
Avg Arrival Delay (Min) = CALCULATE(AVERAGE(fact_flights[arr_delay_min]), fact_flights[is_cancelled] = 0)
Total Delay Minutes = CALCULATE(SUM(fact_flights[arr_delay_min]), fact_flights[is_delayed] = 1)
Affected Passengers = CALCULATE(SUM(fact_flights[passengers]), fact_flights[is_delayed] = 1 || fact_flights[is_cancelled] = 1)
```

## 3. 3-Page Report Layout (Step P13)
* **Page 1 — Executive Overview:** 4 KPI cards (`Total Flights`, `OTP %`, `Avg Arrival Delay`, `Cancellation Rate %`), Monthly Line & Stacked Column chart (`month_name` vs. `Avg Arrival Delay` & `Cancellation Rate %`), Airline `OTP %` Clustered Bar chart, and `cause_category` Donut chart.
* **Page 2 — Region, Airport & Route Performance:** Origin Region Clustered Bar chart, India City Bubble Map, Top Delayed Routes Matrix (`Total Flights >= 15`), and Departure Window Clustered Column chart.
* **Page 3 — Delay Causes & Cancellations:** 2 KPI cards (`Total Delay Minutes`, `Affected Passengers`), Disruption Cause Stacked Bar chart (`Delayed` vs. `Cancelled`), Season vs. Cause Stacked Column chart, and Flight Detail Table.
* **Global Synced Slicers:** Season, Airline, Origin Region, and Carrier Type.
* **Drill-Through:** Add a hidden **`Airline Drill-Through`** page keyed on `dim_airline[airline_name]` showing airline-specific OTP %, monthly trend, and delayed flight records.

## 4. Formatting & Color Palette
* **Primary Navy:** `#1B365D` | **Positive Teal:** `#2A9D8F` | **Warning Amber:** `#E9A825` | **Alert Coral:** `#D9534F`
* **Canvas / Cards:** Off-white canvas `#F5F7FA`, white cards `#FFFFFF`, dark charcoal text `#1F2937`.
