# Airline Delay and Cancellation Analysis (India Domestic — 2025)

* **Student Name:** Rudra Pratap Yadav
* **Roll No.:** 2500320100955
* **GitHub Repository:** https://github.com/Rudra0510/AirlineDelayAndCancellationAnalysis_2500320100955_RudraPratapYadav

## Problem Statement
Frequent flight delays and cancellations across Indian domestic airlines disrupt passenger travel plans, lower customer satisfaction, and raise operating costs for carriers and airport operators. Without a structured analysis of historical flight logs, operations teams cannot easily pinpoint which airlines, routes, months, departure windows, or root causes drive the majority of disruptions. This project cleans, models, and analyzes domestic flight data using Excel, Python, SQLite (with Oracle SQL notes), Streamlit, and Power BI to quantify reliability gaps and deliver data-backed recommendations.

## Key Results (Verified Numbers)
| Metric | Value |
| :--- | :--- |
| **Total Cleaned Flights** | 2,400 (2,310 operated, 90 cancelled) |
| **On-Time Performance (OTP %)** | 61.58% (1,478 flights arriving < 15 min late) |
| **Delayed Flights (>= 15 min)** | 832 (36.02% of operated flights) |
| **Cancellation Rate** | 3.75% (90 flights) |
| **Average Arrival Delay** | 16.28 min (all operated) / 43.53 min (delayed only) |
| **Total Delay Minutes Lost** | 36,217.0 minutes |
| **Passengers Impacted** | 142,135 of 370,657 total passengers |
| **Best Airline (OTP %)** | Akasa Air — 66.38% OTP (12.26 min avg delay); Vistara lowest cancellations (1.40%) |
| **Worst Airline (OTP %)** | SpiceJet — 51.09% OTP (23.61 min avg delay, 7.66% cancellations) |
| **Peak Disruption Months** | July (24.68 min avg delay, 6.0% cancel rate) & December (24.13 min, 5.0% cancel rate) |
| **Worst Origin Regions** | West (17.31 min avg delay) & North (17.24 min) vs. East (12.38 min) |
| **Top Disruption Cause** | Late Aircraft (282 flights; 11,919 delay min), followed by Carrier Operations (234 flights; 8,631 min) |
| **Worst Departure Window** | Evening (19.97 min avg delay vs. Morning 12.34 min); Night highest cancellation rate (4.90%) |
| **Worst Routes (n >= 15)** | BOM -> LKO (30.50 min, n=18), DEL -> LKO (30.10 min, n=20), BOM -> DEL (25.76 min, n=74) |

## Folder Structure
```text
airline-delay-analysis/
├── app/
│   └── streamlit_app.py                         # Interactive Streamlit dashboard (P11)
├── data/
│   ├── raw/                                     # Raw synthetic CSVs with injected quality issues (P4)
│   │   ├── airlines_raw.csv
│   │   ├── airports_raw.csv
│   │   ├── delay_causes_raw.csv
│   │   └── flights_raw.csv
│   ├── clean/                                   # Cleaned star-schema CSVs + audit log (P6)
│   │   ├── dim_airline.csv
│   │   ├── dim_airport.csv
│   │   ├── dim_date.csv
│   │   ├── dim_delay_cause.csv
│   │   ├── fact_flights.csv
│   │   └── data_quality_log.csv
│   └── airline_analytics.db                     # SQLite star-schema database (P8)
├── dashboard/
|   ├── Screenshot 1                             # Dashboard Screenshot
|   └── Screenshot 2                             
├── docs/
│   ├── 01_problem_and_synopsis.md               # Problem statement, objectives & 6-week synopsis (P1–P2)
│   ├── 02_data_dictionary.md                    # Excel-ready data dictionary (P5)
│   ├── 03_powerbi_guide.md                      # Power BI model, DAX measures & 3-page layout (P12–P13)
│   └── Airline_Delay_Cancellation_SRS.docx      # Software Requirements Specification (P3)
├── notebooks/
│   └── airline_delay_analysis.ipynb             # Explanatory Jupyter Notebook (P10)
├── presentation/
│   ├── Airline_Delay_Cancellation_Analysis.pptx # PowerPoint presentation
│   └── Airline_Delay_Cancellation_Analysis.pdf  # PDF export of presentation
├── reports/
│   ├── kpis.json                                # Computed operational KPIs (P9)
│   ├── charts/                                  # 4 labeled PNG charts (P9)
│   │   ├── chart1_monthly_trend.png
│   │   ├── chart2_by_region.png
│   │   ├── chart3_by_delay_cause.png
│   │   └── chart4_problem_area_routes.png
│   └── sql_outputs/                             # 7 exported SQL query result CSVs (P8)
├── sql/
│   ├── schema.sql                               # Star-schema DDL with PK, FK, CHECK constraints (P7)
│   └── queries.sql                              # 7 analytical queries with Oracle SQL notes (P8)
├── scripts/
│   ├── clean_data.py                            # Pandas cleaning & quality logging pipeline (P6)
│   ├── load_and_query.py                        # SQLite loader & SQL query runner (P8)
│   └── analyze_and_plot.py                      # KPI calculator & chart generator (P9)
└── README.md
```

## How to Run (5 Steps)
1. **Install dependencies:**
   ```bash
   python -m pip install pandas matplotlib streamlit jupyter
   ```
2. **Clean raw data and generate the audit log:**
   ```bash
   python src/clean_data.py
   ```
3. **Build the SQLite star-schema database and export all 7 SQL query results:**
   ```bash
   python src/load_and_query.py
   ```
4. **Compute KPIs (`reports/kpis.json`) and generate the 4 PNG charts:**
   ```bash
   python src/analyze_and_plot.py
   ```
5. **Launch the interactive Streamlit dashboard (or open `notebooks/airline_delay_analysis.ipynb` in Jupyter):**
   ```bash
   python -m streamlit run app/streamlit_app.py
   ```

## Data Source
* **Type:** Synthetic Indian Domestic Flight Dataset (Calendar Year 2025), designed for end-to-end data analytics coursework.
* **Coverage:** 6 major Indian domestic airlines (`6E`, `AI`, `IX`, `QP`, `SG`, `UK`), 12 major Indian airports across 4 regions (`North`, `South`, `East`, `West`), 5 standard disruption causes (`WTH`, `CAR`, `ATC`, `LAC`, `SEC`, plus `UNK` added during cleaning), and 2,450 raw flight rows cleaned to 2,400 unique flights.

## Assumptions
1. **On-Time Benchmark:** A flight is classified as On-Time if it operated (`is_cancelled = 0`) and arrived less than 15 minutes late (`arr_delay_min < 15`).
2. **Average Delay Scope:** Average arrival delay is computed over operated flights only because cancelled flights have `NULL` arrival delays.
3. **Total Delay Minutes:** Sums arrival delay minutes across delayed flights (`arr_delay_min >= 15`) to represent passenger time lost.
4. **Route Ranking Threshold:** Problem-area route rankings require at least 15 operated flights to avoid small-sample distortion.
5. **No Silent Row Drops:** Only logged duplicate primary keys (50 flight duplicates and 3 dimension duplicates) are removed; missing or invalid values are imputed and recorded in `data/clean/data_quality_log.csv`.

## AI Usage
AI assistance (Google Gemini) was used as a guided collaborator across the project lifecycle to structure the synopsis and SRS, design the synthetic dataset schema and intentional quality issues, draft and verify the Python cleaning/SQL/visualization/Streamlit scripts, and format the Power BI DAX measures and documentation. All scripts were executed and every reported number in this README was verified directly against `reports/kpis.json` and `reports/sql_outputs/`.

## Demo Link
* **GitHub Repository:** https://github.com/Rudra0510/AirlineDelayAndCancellationAnalysis_2500320100955_RudraPratapYadav