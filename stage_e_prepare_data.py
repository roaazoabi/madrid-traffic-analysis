"""
=================================================================================
Stage E - Dashboard Data Preparation
=================================================================================
This script:
1. Connects to the DuckLake (full_lake)
2. Runs 6 analytical SQL queries
3. Saves results to SQLite (our "GOLD" database)
4. Saves sample rows from events and sensors tables

The SQLite database will be used by the Streamlit dashboard.
=================================================================================
"""

import duckdb
import sqlite3
import os
from pathlib import Path

# =============================================================================
# CONFIG
# =============================================================================

# DuckLake configuration (FULL lake)
LAKE_META = "full_lake.ducklake"
LAKE_FILES = "full_lake.ducklake.files"
CATALOG = "full_dl"

# SQLite output (GOLD database for dashboard)
SQLITE_DB = "dashboard_gold.db"

# Sample sizes
EVENTS_SAMPLE_SIZE = 500
SENSORS_SAMPLE_SIZE = 200

# =============================================================================
# SQL QUERIES - 6 Analytical Questions
# =============================================================================

QUERIES = {
    # -------------------------------------------------------------------------
    # Q1: Peak Hours by Sensor Type
    # For each sensor type (M30/URB/other), what are the top 3 busiest hours?
    # Techniques: CTE, JOIN, DENSE_RANK, PARTITION BY
    # -------------------------------------------------------------------------
    "q1_peak_hours_by_type": """
        WITH hourly_by_type AS (
            SELECT 
                s.element_type,
                EXTRACT(HOUR FROM e.entry_date) AS hour,
                AVG(e.traffic_intensity) AS avg_intensity,
                COUNT(*) AS num_readings,
                DENSE_RANK() OVER(PARTITION BY s.element_type ORDER BY AVG(e.traffic_intensity) DESC) AS rank
            FROM events e
            JOIN sensors s ON e.sensor_id = s.id
            GROUP BY s.element_type, EXTRACT(HOUR FROM e.entry_date)
        )
        SELECT 
            element_type,
            hour,
            ROUND(avg_intensity, 2) AS avg_intensity,
            num_readings,
            rank
        FROM hourly_by_type
        WHERE rank <= 3
        ORDER BY element_type, rank
    """,

    # -------------------------------------------------------------------------
    # Q2: CUBE Analysis - Traffic by (Type, District, Day of Week)
    # Multi-dimensional analysis with all possible groupings
    # Techniques: JOIN, CUBE, GROUPING, HAVING
    # -------------------------------------------------------------------------
    "q2_cube_analysis": """
        SELECT 
            COALESCE(s.element_type, 'ALL') AS element_type,
            COALESCE(CAST(s.district AS VARCHAR), 'ALL') AS district,
            COALESCE(CAST(EXTRACT(DOW FROM e.entry_date) AS VARCHAR), 'ALL') AS day_of_week,
            SUM(e.traffic_intensity) AS total_traffic,
            COUNT(*) AS num_readings,
            ROUND(AVG(e.traffic_intensity), 2) AS avg_traffic
        FROM events e
        JOIN sensors s ON e.sensor_id = s.id
        GROUP BY CUBE(s.element_type, s.district, EXTRACT(DOW FROM e.entry_date))
        HAVING SUM(e.traffic_intensity) > 50000
        ORDER BY total_traffic DESC
        LIMIT 200
    """,

    # -------------------------------------------------------------------------
    # Q3: Monthly Trend with Growth Rate
    # How did traffic change month over month? What's the growth rate?
    # Techniques: CTE, JOIN, LAG, PARTITION BY, Nested Window Functions
    # -------------------------------------------------------------------------
    "q3_monthly_trend": """
        WITH monthly AS (
            SELECT 
                DATE_TRUNC('month', e.entry_date) AS month,
                s.element_type,
                SUM(e.traffic_intensity) AS monthly_traffic,
                COUNT(*) AS num_readings
            FROM events e
            JOIN sensors s ON e.sensor_id = s.id
            GROUP BY DATE_TRUNC('month', e.entry_date), s.element_type
        )
        SELECT 
            CAST(month AS VARCHAR) AS month,
            element_type,
            monthly_traffic,
            num_readings,
            LAG(monthly_traffic) OVER(PARTITION BY element_type ORDER BY month) AS prev_month_traffic,
            ROUND(100.0 * (monthly_traffic - LAG(monthly_traffic) OVER(PARTITION BY element_type ORDER BY month)) / 
                  NULLIF(LAG(monthly_traffic) OVER(PARTITION BY element_type ORDER BY month), 0), 2) AS growth_pct
        FROM monthly
        ORDER BY element_type, month
    """,

    # -------------------------------------------------------------------------
    # Q4: District Ranking with Cumulative Percentage
    # Which districts are busiest? What's each district's share of total traffic?
    # Techniques: JOIN, Nested Windows, Running Total, HAVING
    # -------------------------------------------------------------------------
    "q4_district_ranking": """
        SELECT 
            CAST(s.district AS INTEGER) AS district,
            SUM(e.traffic_intensity) AS total_traffic,
            COUNT(*) AS num_readings,
            COUNT(DISTINCT e.sensor_id) AS num_sensors,
            ROUND(100.0 * SUM(e.traffic_intensity) / SUM(SUM(e.traffic_intensity)) OVER(), 2) AS pct_of_total,
            ROUND(100.0 * SUM(SUM(e.traffic_intensity)) OVER(ORDER BY SUM(e.traffic_intensity) DESC) / 
                  SUM(SUM(e.traffic_intensity)) OVER(), 2) AS cumulative_pct
        FROM events e
        JOIN sensors s ON e.sensor_id = s.id
        WHERE s.district IS NOT NULL
        GROUP BY s.district
        HAVING SUM(e.traffic_intensity) > 0
        ORDER BY total_traffic DESC
    """,

    # -------------------------------------------------------------------------
    # Q5: Weekday vs Weekend Analysis
    # Is traffic higher on weekdays or weekends? How does it vary by hour and type?
    # Techniques: JOIN, CASE, Nested Windows, HAVING
    # -------------------------------------------------------------------------
    "q5_weekday_weekend": """
        SELECT 
            s.element_type,
            CASE 
                WHEN EXTRACT(DOW FROM e.entry_date) IN (0, 6) THEN 'Weekend'
                ELSE 'Weekday'
            END AS day_type,
            EXTRACT(HOUR FROM e.entry_date) AS hour,
            ROUND(AVG(e.traffic_intensity), 2) AS avg_traffic,
            COUNT(*) AS num_readings,
            ROUND(AVG(AVG(e.traffic_intensity)) OVER(PARTITION BY s.element_type), 2) AS type_avg,
            ROUND(100.0 * AVG(e.traffic_intensity) / 
                  AVG(AVG(e.traffic_intensity)) OVER(PARTITION BY s.element_type), 2) AS pct_of_type_avg
        FROM events e
        JOIN sensors s ON e.sensor_id = s.id
        GROUP BY s.element_type, day_type, EXTRACT(HOUR FROM e.entry_date)
        HAVING AVG(e.traffic_intensity) > 10
        ORDER BY s.element_type, day_type, hour
    """,

    # -------------------------------------------------------------------------
    # Q6: Top and Bottom Sensors Performance
    # Which sensors have highest/lowest average traffic? With full details.
    # Techniques: CTE, JOIN, NTILE, Percentile Analysis
    # -------------------------------------------------------------------------
    "q6_sensor_performance": """
        WITH sensor_stats AS (
            SELECT 
                s.id AS sensor_id,
                s.name,
                CAST(s.district AS INTEGER) AS district,
                s.element_type,
                ROUND(s.latitude, 4) AS latitude,
                ROUND(s.longitude, 4) AS longitude,
                ROUND(AVG(e.traffic_intensity), 2) AS avg_traffic,
                COUNT(*) AS num_readings,
                NTILE(10) OVER(ORDER BY AVG(e.traffic_intensity)) AS decile
            FROM events e
            JOIN sensors s ON e.sensor_id = s.id
            GROUP BY s.id, s.name, s.district, s.element_type, s.latitude, s.longitude
        )
        SELECT * FROM sensor_stats
        WHERE decile = 1 OR decile = 10
        ORDER BY avg_traffic DESC
    """
}

# Additional query for hourly pattern (for interactive chart)
EXTRA_QUERIES = {
    "hourly_pattern": """
        SELECT 
            EXTRACT(HOUR FROM e.entry_date) AS hour,
            s.element_type,
            ROUND(AVG(e.traffic_intensity), 2) AS avg_traffic,
            COUNT(*) AS num_readings
        FROM events e
        JOIN sensors s ON e.sensor_id = s.id
        GROUP BY EXTRACT(HOUR FROM e.entry_date), s.element_type
        ORDER BY hour, element_type
    """,

    "daily_pattern": """
        SELECT 
            EXTRACT(DOW FROM e.entry_date) AS day_of_week,
            CASE EXTRACT(DOW FROM e.entry_date)
                WHEN 0 THEN 'Sunday'
                WHEN 1 THEN 'Monday'
                WHEN 2 THEN 'Tuesday'
                WHEN 3 THEN 'Wednesday'
                WHEN 4 THEN 'Thursday'
                WHEN 5 THEN 'Friday'
                WHEN 6 THEN 'Saturday'
            END AS day_name,
            ROUND(AVG(e.traffic_intensity), 2) AS avg_traffic,
            COUNT(*) AS num_readings
        FROM events e
        JOIN sensors s ON e.sensor_id = s.id
        GROUP BY EXTRACT(DOW FROM e.entry_date)
        ORDER BY day_of_week
    """,

    "district_summary": """
        SELECT 
            CAST(s.district AS INTEGER) AS district,
            s.element_type,
            COUNT(DISTINCT s.id) AS num_sensors,
            ROUND(AVG(e.traffic_intensity), 2) AS avg_traffic,
            SUM(e.traffic_intensity) AS total_traffic
        FROM events e
        JOIN sensors s ON e.sensor_id = s.id
        WHERE s.district IS NOT NULL
        GROUP BY s.district, s.element_type
        ORDER BY district, element_type
    """
}

# =============================================================================
# HELPERS
# =============================================================================

def connect_to_ducklake():
    """Connect to DuckDB and attach the DuckLake catalog."""
    if not os.path.exists(LAKE_META):
        raise FileNotFoundError(f"Lake metadata not found: {LAKE_META}")
    if not os.path.isdir(LAKE_FILES):
        raise FileNotFoundError(f"Lake files directory not found: {LAKE_FILES}")

    con = duckdb.connect()

    try:
        con.execute("INSTALL ducklake;")
    except duckdb.Error:
        pass
    con.execute("LOAD ducklake;")

    con.execute(f"ATTACH 'ducklake:{LAKE_META}' AS {CATALOG} (DATA_PATH '{LAKE_FILES}');")
    con.execute(f"USE {CATALOG};")

    return con


def create_sqlite_db():
    """Create a fresh SQLite database (delete if exists)."""
    if os.path.exists(SQLITE_DB):
        os.remove(SQLITE_DB)
        print(f"Removed existing {SQLITE_DB}")

    conn = sqlite3.connect(SQLITE_DB)
    return conn


def save_query_to_sqlite(duck_con, sqlite_conn, query_name, query_sql):
    """Execute query on DuckDB and save results to SQLite."""
    print(f"  Running: {query_name}...")

    try:
        result = duck_con.execute(query_sql).fetchdf()
        rows = len(result)

        result.to_sql(query_name, sqlite_conn, if_exists='replace', index=False)
        print(f"Saved {rows:,} rows to '{query_name}'")

        return rows
    except Exception as e:
        print(f"Error: {e}")
        return 0


def save_samples_to_sqlite(duck_con, sqlite_conn):
    """Save sample rows from events and sensors tables."""
    print("\nSaving sample data...")

    # Events sample (stratified by month)
    events_sample_sql = f"""
        WITH sampled AS (
            SELECT *
            FROM events
            QUALIFY row_number() OVER (PARTITION BY year(event_date), month(event_date) ORDER BY random()) <= 50
        )
        SELECT * FROM sampled
        LIMIT {EVENTS_SAMPLE_SIZE}
    """

    try:
        events_df = duck_con.execute(events_sample_sql).fetchdf()
        events_df.to_sql('sample_events', sqlite_conn, if_exists='replace', index=False)
        print(f"Saved {len(events_df):,} sample events")
    except Exception as e:
        print(f"Error saving events sample: {e}")

    # Sensors sample
    sensors_sample_sql = f"""
        SELECT * FROM sensors
        ORDER BY random()
        LIMIT {SENSORS_SAMPLE_SIZE}
    """

    try:
        sensors_df = duck_con.execute(sensors_sample_sql).fetchdf()
        sensors_df.to_sql('sample_sensors', sqlite_conn, if_exists='replace', index=False)
        print(f"Saved {len(sensors_df):,} sample sensors")
    except Exception as e:
        print(f"Error saving sensors sample: {e}")


def create_feedback_table(sqlite_conn):
    """Create a table for user feedback in the dashboard."""
    cursor = sqlite_conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS user_feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            name TEXT,
            rating INTEGER,
            comment TEXT
        )
    """)
    sqlite_conn.commit()
    print("\nCreated user_feedback table")


def print_sqlite_summary(sqlite_conn):
    """Print summary of all tables in SQLite database."""
    cursor = sqlite_conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name;")
    tables = cursor.fetchall()

    print("\n" + "=" * 60)
    print("SQLite Database Summary")
    print("=" * 60)

    for (table_name,) in tables:
        cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
        row_count = cursor.fetchone()[0]

        cursor.execute(f"PRAGMA table_info({table_name})")
        col_count = len(cursor.fetchall())

        print(f"  {table_name}: {row_count:,} rows, {col_count} columns")

    # File size
    size_bytes = os.path.getsize(SQLITE_DB)
    size_kb = size_bytes / 1024
    print(f"\nDatabase size: {size_kb:.2f} KB")

# =============================================================================
# MAIN
# =============================================================================

def main():
    print("=" * 70)
    print("Stage E - Preparing Dashboard Data")
    print("=" * 70)

    duck_con = None
    sqlite_conn = None

    try:
        # Connect to DuckLake
        print("\n1. Connecting to DuckLake...")
        duck_con = connect_to_ducklake()
        print("Connected to DuckLake")

        # Create SQLite database
        print("\n2. Creating SQLite database...")
        sqlite_conn = create_sqlite_db()
        print(f"Created {SQLITE_DB}")

        # Run main queries
        print("\n3. Running analytical queries...")
        for query_name, query_sql in QUERIES.items():
            save_query_to_sqlite(duck_con, sqlite_conn, query_name, query_sql)

        # Run extra queries for visualizations
        print("\n4. Running extra queries for visualizations...")
        for query_name, query_sql in EXTRA_QUERIES.items():
            save_query_to_sqlite(duck_con, sqlite_conn, query_name, query_sql)

        # Save samples
        print("\n5. Saving sample data...")
        save_samples_to_sqlite(duck_con, sqlite_conn)

        # Create feedback table
        print("\n6. Creating feedback table...")
        create_feedback_table(sqlite_conn)

        # Commit and print summary
        sqlite_conn.commit()
        print_sqlite_summary(sqlite_conn)

        print("\n" + "=" * 70)
        print("Stage E - Data preparation completed successfully!")
        print(f"Output: {SQLITE_DB}")
        print("=" * 70)

    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()

    finally:
        if duck_con:
            duck_con.close()
        if sqlite_conn:
            sqlite_conn.close()

if __name__ == "__main__":
    main()