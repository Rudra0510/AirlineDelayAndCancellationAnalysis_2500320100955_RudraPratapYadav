# Project Definition & Synopsis — Airline Delay and Cancellation Analysis

* **Student Name:** Rudra Pratap Yadav
* **Roll No.:** 2500320100955
* **Domain:** Travel, Transport, and Food
* **GitHub Repository:** https://github.com/Rudra0510/AirlineDelayAndCancellationAnalysis_2500320100955_RudraPratapYadav

## Part A: Problem Statement, Objectives & Business Questions (Step P1)

### Problem Statement
Frequent flight delays and cancellations across Indian domestic airlines disrupt passenger schedules, hurt customer satisfaction, and drive up operational costs for carriers and airport operators. Without a structured analysis of historical flight records, operations teams struggle to pinpoint which airlines, routes, time windows, and root causes contribute most to these disruptions. This project cleans, models, and analyzes domestic flight data using Excel, Python, SQLite, and Power BI to quantify delay patterns and provide data-backed recommendations for improving on-time performance.

### 4 Measurable Objectives
1. **Clean and validate 100% of raw flight records** by resolving duplicates, missing values, invalid durations, and inconsistent text, documenting every fix in `data/clean/data_quality_log.csv`.
2. **Design and load a normalized star schema** in SQLite (with Oracle SQL compatibility notes) and execute 7 analytical SQL queries to summarize airline, airport, route, and monthly performance.
3. **Quantify key operational KPIs**—including On-Time Performance (OTP %), average arrival delay (minutes), cancellation rate (%), and total delay minutes—across airlines, regions, and delay categories.
4. **Deliver two interactive dashboards** (a Streamlit web app and a 3-page Power BI report) that highlight top delay-prone routes, peak disruption months, and primary delay causes for decision-makers.

### 5 Business Questions
1. Which airlines achieve the highest and lowest On-Time Performance (OTP %) and cancellation rates?
2. How do average delays and cancellation rates trend across months and seasons, including month-over-month shifts?
3. Which regions, hub airports, and origin–destination routes suffer the most severe arrival delays?
4. Which delay and cancellation causes (weather, carrier operations, air traffic control, late aircraft, or security) account for the largest share of lost time?
5. How does the scheduled departure window (morning, afternoon, evening, or night) impact delay duration and cancellation risk?

## Part B: One-Page Project Synopsis (Step P2)

### Problem
Frequent flight delays and cancellations across Indian domestic airlines disrupt passenger schedules, lower customer satisfaction, and raise operating costs for airlines and airports. Without a clear analysis of past flight records, operations teams cannot easily identify which airlines, routes, months, or causes drive the most disruptions. This project analyzes domestic flight data using Excel, Python, and Power BI to uncover delay and cancellation patterns and suggest practical ways to improve on-time performance.

### Scope (In / Out)
* **In Scope:** Indian domestic commercial flights across 6 major carriers and 12 hub airports over calendar year 2025; data cleaning and quality logging; star-schema SQL modeling; KPI computation and 4 PNG charts; interactive Streamlit and Power BI dashboards; SRS, presentation, and `README.md`.
* **Out of Scope:** International flights, real-time live flight tracking APIs, machine-learning delay prediction models, ticket pricing or revenue loss calculations, and crew scheduling systems.

### Data Source
A structured synthetic dataset of Indian domestic flight records generated specifically for this project (`data/raw/`), modeling 6 airlines, 12 airports across 4 Indian regions, 5 disruption causes, and 2,450 raw flight records (2,400 unique flights after logged deduplication) with realistic seasonality and intentional data-quality issues.

### Tools
* **Excel:** Initial data inspection and data dictionary documentation.
* **Python (`pandas`, `matplotlib`, `Jupyter`, `Streamlit`, `sqlite3`):** Data cleaning, quality logging, database loading, KPI calculation, chart generation, notebook reporting, and web dashboard.
* **Power BI Desktop:** Star-schema data modeling, DAX measures, and a 3-page interactive executive report.
* **SQL (SQLite / Oracle syntax notes) & draw.io:** Database schema design, analytical queries, and ER diagramming.

### Deliverables
* Project Definition, Synopsis, Software Requirements Specification (`Airline_Delay_Cancellation_SRS.docx`), and Data Dictionary.
* Raw and cleaned CSV datasets (`data/raw/`, `data/clean/`) plus `data_quality_log.csv`.
* Star-schema SQL scripts (`sql/schema.sql`, `sql/queries.sql`), SQLite database (`data/airline_analytics.db`), and 7 query output CSVs.
* KPI summary (`reports/kpis.json`), 4 PNG charts, explanatory Jupyter Notebook, Streamlit app, Power BI guide, PowerPoint/PDF deck, and `README.md`.

### 6-Week Plan
| Week | Phase | Key Activities & Outputs |
| :--- | :--- | :--- |
| **Week 1** | Problem & Planning | Finalize problem statement, objectives, business questions, synopsis, and SRS document (P1–P3). |
| **Week 2** | Dataset & Dictionary | Prepare raw flight CSVs with known quality issues and build the data dictionary (P4–P5). |
| **Week 3** | Data Cleaning | Write and run `scripts/clean_data.py`, save cleaned CSVs, and produce `data_quality_log.csv` (P6). |
| **Week 4** | Data Modeling & SQL | Design the star schema and ER diagram, load SQLite, and execute 7 SQL queries (P7–P8). |
| **Week 5** | Analysis & Dashboards | Compute KPIs, generate 4 PNG charts, build the Jupyter Notebook, and create the Streamlit app (P9–P11). |
| **Week 6** | Power BI & Packaging | Complete the Power BI model, DAX measures, 3-page report, PPT deck, and `README.md` (P12–P13, P16). |

### Expected Outcome
A complete, reproducible end-to-end analytics project that reveals which Indian domestic airlines, regions, routes, months, and root causes contribute most to delays and cancellations, backed by clean datasets, verified SQL outputs, and interactive dashboards ready for presentation.
