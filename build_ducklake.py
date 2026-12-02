"""
=================================================================================
Stage B - Creating DuckLake (Traffic Data)
=================================================================================
In this script, we build a DuckLake using DuckDB for our traffic dataset.

We load two CSV files:
1) traffic_data_2024.csv  -> saved as table 'events'
   - We add a parsed date column (event_date) from entry_date
   - We store the data in partitions by: year(event_date), month(event_date)

2) traffic_sensors.csv -> saved as table 'sensors'
   - This table has no date/time column, so we store it without partitioning

The script can create:
- FULL lake (for local use only, not for submission)
- SAMPLE lake (for submission): keeps a good distribution by taking up to N rows per month
  and also a sample from the sensors table.

IMPORTANT:
- For submission, we set BUILD_FULL_LAKE = False.
- We submit ONLY:
  sample_lake.ducklake  +  sample_lake.ducklake.files/

=================================================================================
"""

import os
from pathlib import Path
import duckdb

# =============================================================================
# CONFIG
# =============================================================================

# Path to the main (large) CSV file
CSV_PATH = r"traffic_data_2024.csv"

# Name of the date column in the main CSV (used to derive year/month partitions)
DATE_COL = "entry_date"

# Second CSV file (additional table without time)
SENSORS_CSV_PATH = r"traffic_sensors.csv"

# Table names inside the lake catalog
EVENTS_TABLE_NAME = "events"
SENSORS_TABLE_NAME = "sensors"

# FULL lake outputs: metadata catalog file + folder where Parquet data files are stored
FULL_LAKE_META = "full_lake.ducklake"
FULL_LAKE_FILES = "full_lake.ducklake.files"

# SAMPLE lake outputs (this for submission): metadata catalog file + folder where Parquet data files are stored
SAMPLE_LAKE_META = "sample_lake.ducklake"
SAMPLE_LAKE_FILES = "sample_lake.ducklake.files"

# DuckLake catalog names (aliases used inside DuckDB)
FULL_CATALOG = "full_dl"
SAMPLE_CATALOG = "sample_dl"

# Whether to build the FULL lake in addition to the SAMPLE lake
# if it is False -> only SAMPLE
# if it is True -> SAMPLE and FULL
BUILD_FULL_LAKE = True

# Print verification queries (row count + distribution by month) for FULL/SAMPLE
# This is For Ourselves
DEBUG_VERIFY = True

# Sampling for events: maximum number of rows to keep per (year, month) group
N_PER_MONTH = 200

# Sampling for sensors
SENSORS_SAMPLE_N = 200

# =============================================================================
# HELPERS
# =============================================================================

def ensure_dir(path_str: str) -> None:
    """Create directory if it doesn't exist."""
    Path(path_str).mkdir(parents=True, exist_ok=True)

def attach_ducklake(
    con: duckdb.DuckDBPyConnection,
    catalog: str,
    meta_file: str,
    data_path: str
) -> None:
    """
    Connect DuckDB to a DuckLake catalog.
    meta_file  -> the DuckLake catalog (metadata) file.
    data_path  -> the directory where DuckLake stores the Parquet files.
    catalog    -> the alias name We will use later with: USE <catalog>;
    """
    ensure_dir(data_path)

    # Install and load the DuckLake extension
    con.execute("INSTALL ducklake;")
    con.execute("LOAD ducklake;")

    # Attach the DuckLake catalog to DuckDB
    con.execute(f"ATTACH 'ducklake:{meta_file}' AS {catalog} (DATA_PATH '{data_path}');")

def use_catalog(con: duckdb.DuckDBPyConnection, catalog: str) -> None:
    """Select the active DuckLake catalog for subsequent SQL statements."""
    con.execute(f"USE {catalog};")

def verify_tables_and_counts(con: duckdb.DuckDBPyConnection, catalog: str) -> None:
    """
    Print the list of tables in the given DuckLake catalog
    and the number of rows in each table.
    """
    use_catalog(con, catalog)

    print(f"\nVerifying tables in '{catalog}' lake:")
    tables = con.execute("SHOW TABLES;").fetchall()

    for (t,) in tables:
        cnt = con.execute(f"SELECT COUNT(*) FROM {t};").fetchone()[0]
        print(f" - {t}: {cnt:,} rows")


# -------------------------
# EVENTS (partitioned table)
# -------------------------

def create_events_schema(con: duckdb.DuckDBPyConnection, csv_path: str, date_col: str) -> None:
    """Create events table schema only (no rows yet) and add parsed event_date."""
    con.execute(f"""
        CREATE TABLE {EVENTS_TABLE_NAME} AS
        SELECT
            *,
            TRY_CAST({date_col} AS DATE) AS event_date
        FROM read_csv_auto('{csv_path}')
        LIMIT 0;
    """)

def set_events_partitioning(con: duckdb.DuckDBPyConnection) -> None:
    """Partition events storage by year/month of event_date."""
    con.execute(f"""
        ALTER TABLE {EVENTS_TABLE_NAME}
        SET PARTITIONED BY (year(event_date), month(event_date));
    """)

def insert_all_events(con: duckdb.DuckDBPyConnection, csv_path: str, date_col: str) -> None:
    """Insert all event rows (skip rows where event_date cannot be parsed)."""
    con.execute(f"""
        INSERT INTO {EVENTS_TABLE_NAME}
        SELECT
            *,
            TRY_CAST({date_col} AS DATE) AS event_date
        FROM read_csv_auto('{csv_path}')
        WHERE TRY_CAST({date_col} AS DATE) IS NOT NULL;
    """)

def insert_sampled_events(con: duckdb.DuckDBPyConnection, csv_path: str, date_col: str, n_per_month: int) -> None:
    """Insert a stratified sample of events: up to n_per_month per (year, month)."""
    con.execute(f"""
        WITH parsed AS (
            SELECT
                *,
                TRY_CAST({date_col} AS DATE) AS event_date
            FROM read_csv_auto('{csv_path}')
            WHERE TRY_CAST({date_col} AS DATE) IS NOT NULL
        ),
        with_ym AS (
            SELECT
                *,
                year(event_date) AS y,
                month(event_date) AS m
            FROM parsed
        ),
        sampled AS (
            SELECT *
            FROM with_ym
            QUALIFY row_number() OVER (PARTITION BY y, m ORDER BY random()) <= {n_per_month}
        )
        INSERT INTO {EVENTS_TABLE_NAME}
        SELECT sampled.* EXCLUDE (y, m)
        FROM sampled;
    """)

def build_events_table(
    con: duckdb.DuckDBPyConnection,
    catalog: str,
    csv_path: str,
    date_col: str,
    mode: str,
    n_per_month: int = 0
) -> None:
    """
    Build the events table inside a given DuckLake catalog (FULL or SAMPLE).
    - FULL: insert all rows
    - SAMPLE: insert stratified sample (n_per_month per month)
    """
    use_catalog(con, catalog)
    create_events_schema(con, csv_path, date_col)
    set_events_partitioning(con)

    if mode == "full":
        insert_all_events(con, csv_path, date_col)
    elif mode == "sample":
        insert_sampled_events(con, csv_path, date_col, n_per_month)
    else:
        raise ValueError("mode must be 'full' or 'sample'")

# -------------------------
# SENSORS (non-partitioned table)
# -------------------------

def build_sensors_table_full(con: duckdb.DuckDBPyConnection, catalog: str, sensors_csv: str) -> None:
    """
    Create sensors table from the full sensors CSV (no partitioning).

    NOTE: The sensors table has NO date column, therefore partitioning
    is not applicable for this table.
    """
    use_catalog(con, catalog)
    con.execute(f"""
        CREATE TABLE {SENSORS_TABLE_NAME} AS
        SELECT *
        FROM read_csv_auto('{sensors_csv}');
    """)

def build_sensors_table_sample(con: duckdb.DuckDBPyConnection, catalog: str, sensors_csv: str, n_rows: int) -> None:
    """
    Create a sample sensors table (random N rows) for submission.

    NOTE: The sensors table has NO date column, therefore partitioning
    is not applicable for this table.
    """
    use_catalog(con, catalog)
    con.execute(f"""
        CREATE TABLE {SENSORS_TABLE_NAME} AS
        SELECT *
        FROM read_csv_auto('{sensors_csv}')
        ORDER BY random()
        LIMIT {n_rows};
    """)

# -------------------------
# OPTIONAL verification
# -------------------------

def verify_events_distribution(con: duckdb.DuckDBPyConnection, catalog: str) -> None:
    """
    (Optional) Verification helper we added for ourselves.
    It checks that the events table was created correctly and that the data is spread across
    year/month partitions (both in FULL and SAMPLE).
    """
    use_catalog(con, catalog)

    total = con.execute(f"SELECT COUNT(*) FROM {EVENTS_TABLE_NAME};").fetchone()[0]
    print(f"[{catalog}] Total rows in '{EVENTS_TABLE_NAME}': {total:,}")

    rows = con.execute(f"""
        SELECT
            year(event_date) AS year,
            month(event_date) AS month,
            COUNT(*) AS cnt
        FROM {EVENTS_TABLE_NAME}
        GROUP BY 1, 2
        ORDER BY 1, 2;
    """).fetchall()

    print(f"\n[{catalog}] '{EVENTS_TABLE_NAME}' distribution by year/month:")
    for y, m, c in rows:
        print(f"  year={y}, month={m} -> {c:,} rows")

# =============================================================================
# MAIN
# =============================================================================

def main():
    print("=" * 70)
    print("Creating DuckLake for Traffic Data")
    print("=" * 70)

    # Check if CSV files exist
    if not os.path.exists(CSV_PATH):
        print(f"ERROR: File not found: {CSV_PATH}")
        return

    if not os.path.exists(SENSORS_CSV_PATH):
        print(f"ERROR: File not found: {SENSORS_CSV_PATH}")
        return

    print(f"Found CSV files:")
    print(f"  - {CSV_PATH}")
    print(f"  - {SENSORS_CSV_PATH}")
    print()

    con = None

    try:
        con = duckdb.connect()

        # Build FULL lake if needed (for local use only)
        if BUILD_FULL_LAKE:
            print("Building FULL lake ...")
            attach_ducklake(con, FULL_CATALOG, FULL_LAKE_META, FULL_LAKE_FILES)
            build_events_table(con, FULL_CATALOG, CSV_PATH, DATE_COL, mode="full")
            build_sensors_table_full(con, FULL_CATALOG, SENSORS_CSV_PATH)

            if DEBUG_VERIFY:
                print()
                verify_events_distribution(con, FULL_CATALOG)
                verify_tables_and_counts(con, FULL_CATALOG)

            print("FULL lake created\n")

        # Build SAMPLE lake (for submission)
        print("Building SAMPLE lake ...")
        attach_ducklake(con, SAMPLE_CATALOG, SAMPLE_LAKE_META, SAMPLE_LAKE_FILES)
        build_events_table(con, SAMPLE_CATALOG, CSV_PATH, DATE_COL, mode="sample", n_per_month=N_PER_MONTH)
        build_sensors_table_sample(con, SAMPLE_CATALOG, SENSORS_CSV_PATH, SENSORS_SAMPLE_N)

        if DEBUG_VERIFY:
            print()
            verify_events_distribution(con, SAMPLE_CATALOG)
            verify_tables_and_counts(con, SAMPLE_CATALOG)


        print("Done")

    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()

    finally:
        if con:
            con.close()

if __name__ == "__main__":
    main()