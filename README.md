# 🚗 Madrid Traffic Analysis Dashboard

![Python](https://img.shields.io/badge/Python-3.9%2B-blue) ![DuckDB](https://img.shields.io/badge/DuckDB-Analytics-yellow) ![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-red) ![SQLite](https://img.shields.io/badge/SQLite-GOLD%20Layer-blue)

**Big Data Analysis – Final Project**

An end-to-end Big Data analytics project investigating Madrid's urban traffic patterns through approximately 6.6 GB of traffic sensor data.

[Overview](#overview) • [Features](#features) • [Tech Stack](#tech-stack) • [Project Structure](#project-structure) • [How to Run](#how-to-run)

## Student Details

| Student | Full Name |
|---|---|
| Student 1 | Roaa Zoabi |
| Student 2 | Marwa Abd Alrzaq |

## Overview

This project investigates traffic measurements collected from hundreds of sensors across Madrid during 2024. By combining advanced SQL analytics with interactive visualizations, it explores urban mobility patterns, identifies peak congestion periods, and delivers actionable insights for traffic management.

### Key Highlights

- Efficient processing of 6.6 GB of raw traffic data.
- Six analytical questions addressed using advanced SQL techniques.
- More than five interactive visualizations with real-time filtering.
- Scalable data lake architecture powered by DuckDB and DuckLake.

## Project Stages

### Stage B – Building a DuckLake Data Lake (DuckDB)

Construct a DuckLake-based data lake from raw CSV traffic datasets:

- Load two CSV files containing traffic events and sensor metadata.
- Create structured tables and apply partitioning for efficient storage.
- Generate a FULL data lake for local use and a SAMPLE data lake for submission.

### Stage C – Data Lake Analysis

Connect to DuckLake and perform SQL-based dataset exploration:

- Inspect table schemas and column data types.
- Calculate row counts and identify date ranges.
- Perform data quality checks and compute statistics.
- Automatically generate a Markdown analysis report.

### Stage E – Analytics and Dashboard

Implement the complete analytical and visualization pipeline:

- Execute advanced SQL analytics with DuckDB.
- Build a SQLite GOLD layer containing summarized results.
- Develop an interactive Streamlit dashboard.
- Incorporate a user feedback system.

## Features

| Feature | Description |
|---|---|
| Peak Hours Analysis | Determine the three busiest hours for each sensor type (M30, URB, and other). |
| Multidimensional CUBE Analysis | Examine traffic across every combination of sensor type, district, and day. |
| Monthly Trends | Calculate month-over-month growth rates using LAG window functions. |
| District Ranking | Apply Pareto analysis to identify districts accounting for 80% of total traffic. |
| Weekday vs. Weekend | Compare traffic behavior on workdays and weekends. |
| Sensor Performance | Use NTILE to identify the highest- and lowest-performing sensors. |

## Tech Stack

| Category | Technologies |
|---|---|
| Data Lake | DuckDB, DuckLake, Parquet |
| GOLD Layer | SQLite |
| Analytics | Advanced SQL (CUBE, LAG, NTILE, Window Functions, CTEs) |
| Dashboard | Streamlit |
| Visualization | Matplotlib, Seaborn |
| Language | Python 3.9+ |

## Project Structure

The following structure groups files by their purpose. The category headings are descriptive, not actual subdirectories.

```text
madrid-traffic-analysis/
│
├── Data Pipeline (Python Scripts)
│   ├── build_ducklake.py          # Stage B: Build DuckLake from CSV files
│   ├── stage_c_queries.py         # Stage C: Generate data quality report
│   └── stage_e_prepare_data.py    # Stage E: Create SQLite GOLD database
│
├── Dashboard
│   ├── dashboard.py               # Main Streamlit application
│   └── styles.py                  # Custom CSS styling
│
├── Data Files (Download separately - not included in repo)
│   ├── traffic_data_2024.csv      # Main events dataset (6.58 GB)
│   └── traffic_sensors.csv        # Sensor metadata (944 KB)
│
├── Generated Files (Created by running the scripts)
│   ├── dashboard_gold.db          # SQLite GOLD database (Stage E)
│   ├── full_lake.ducklake          # Full data lake metadata (Stage B)
│   ├── full_lake.ducklake.files/   # Parquet partitions
│   ├── sample_lake.ducklake        # Sample data lake metadata (Stage B)
│   ├── sample_lake.ducklake.files/
│   └── stage_c_info.md            # Auto-generated report (Stage C)
│
└── Documentation
    └── README.md                  # Project documentation
```

## How to Run

### Prerequisites

- Python 3.9 or later.
- Install the required Python packages:

```bash
pip install -r requirements.txt
```

### Step 1: Download the Dataset

Download the CSV files from the **[GO-MO Dataset](https://huggingface.co/datasets/dmariaa70/GO-MO/tree/main)** and place them in the root directory of the project:

- `traffic_data_2024.csv`
- `traffic_sensors.csv`

### Step 2: Build the Data Lake (Stage B)

```bash
python build_ducklake.py
```

Configuration options in `build_ducklake.py`:

| Configuration | Behavior |
|---|---|
| `BUILD_FULL_LAKE = True` | Build both FULL and SAMPLE data lakes. |
| `BUILD_FULL_LAKE = False` | Build only the SAMPLE data lake. |
| `DEBUG_VERIFY = True` | Display row counts and data distribution. |

### Step 3: Generate the Analysis Report (Stage C)

```bash
python stage_c_queries.py
```

Configuration options in `stage_c_queries.py`:

- `USE_SAMPLE = True` — Analyze the sample lake for submission.
- `USE_SAMPLE = False` — Analyze the full lake for local use.

**Output:** `stage_c_info.md` (automatically generated Markdown report).

### Step 4: Prepare Dashboard Data (Stage E)

```bash
python stage_e_prepare_data.py
```

This script performs the following operations:

- Connects to DuckLake using the full dataset.
- Executes all six analytical queries.
- Creates `dashboard_gold.db`.
- Stores summarized tables and sample data.
- Creates the user feedback table.

### Step 5: Launch the Dashboard

```bash
streamlit run dashboard.py
```

## Data Distribution (Full Lake)

| Year | Month | Rows |
|---|---|---:|
| 2024 | January | 14,080,624 |
| 2024 | February | 13,188,212 |
| 2024 | March | 14,097,548 |
| 2024 | April | 13,645,320 |
| 2024 | May | 14,125,288 |
| 2024 | June | 13,665,130 |
| 2024 | July | 14,095,031 |
| 2024 | August | 14,079,676 |
| 2024 | September | 13,600,203 |
| 2024 | October | 14,045,405 |
| 2024 | November | 13,567,896 |
| 2024 | December | 13,993,113 |
| **Total** | | **166,183,446** |

**Sensors table:** 5,258 rows.

## Key Insights

- **Pareto Principle:** Only 57% of districts account for 80% of total traffic.
- **Rush Hour Patterns:** Traffic peaks at 14:00, 18:00, and 19:00 across all sensor types.
- **Weekday Dominance:** Traffic is 25.6% higher on weekdays compared with weekends.
- **Seasonal Trends:** Traffic drops significantly in August and recovers in September.
- **Highway vs. Urban Traffic:** M30 sensors record 100 times more traffic than the quietest urban sensors.

## SQL Techniques Demonstrated

| Technique | Application |
|---|---|
| Window Functions | LAG, NTILE, DENSE_RANK, and running totals. |
| CUBE | Multidimensional grouping. |
| CTEs | Common Table Expressions. |
| Partitioning | Year/month partitions for traffic events. |
| Percentile Analysis | Identification of top and bottom performers. |

## Additional Notes

- SQLite serves as the GOLD layer, storing summarized and presentation-ready data.
- DuckDB is used exclusively for computationally intensive analytics and advanced SQL queries.
- The dashboard queries SQLite only, without directly accessing DuckDB.
- Sample tables use stratified, representative sampling rather than purely random sampling.
- The events table is partitioned by `year(event_date)` and `month(event_date)`.
- The sensors table contains no date column and is not partitioned.

## Known Bugs

None reported.

## Requirements

```text
duckdb>=1.0.0
streamlit>=1.30.0
pandas>=2.0.0
matplotlib>=3.7.0
seaborn>=0.12.0
numpy>=1.24.0
```

## Data Source

| Property | Details |
|---|---|
| Dataset | [GO-MO Dataset](https://huggingface.co/datasets/dmariaa70/GO-MO/tree/main) |
| Description | Madrid Traffic Sensors Data 2024 |
| Original Size | Approximately 6.6 GB |

## Acknowledgments

This project was developed collaboratively as part of the **Big Data Analysis** course at **Hadassah Academic College (2025–2026)**.
