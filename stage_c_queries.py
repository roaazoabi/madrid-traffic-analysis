"""
Stage C - Basic Information Queries
This script connects to the DuckLake and runs SQL queries to extract
basic information about the data. It automatically generates a Markdown
report with the results.
"""

import duckdb
import os
from pathlib import Path

# =============================================================================
# CONFIG
# =============================================================================

# False = FULL lake, True = SAMPLE lake
USE_SAMPLE = False
OUT_MD = "stage_c_info.md"  # markdown output file

# Lake configuration
if USE_SAMPLE:
    LAKE_META = "sample_lake.ducklake"
    LAKE_FILES = "sample_lake.ducklake.files"
    CATALOG = "sample_dl"
else:
    LAKE_META = "full_lake.ducklake"
    LAKE_FILES = "full_lake.ducklake.files"
    CATALOG = "full_dl"

EVENTS_TABLE = "events"
SENSORS_TABLE = "sensors"

# Info from Stage A (Excel) that must appear in the Markdown report
STAGE_A_INFO = {
    "Data source link": "https://huggingface.co/datasets/dmariaa70/GO-MO",
    "Dataset description": "Two CSV files: traffic events data for 2024 (events table) + sensors metadata (sensors table).",
    "Original/raw size":
        ("traffic_data_2024.csv = 6.58 GB\n"
          "- ~8 columns\n"
          "- tens of millions of rows\n\n"
          "traffic_sensors.csv = 944 kB\n"
          "- ~5,260 rows\n"
          "- ~14 columns\n\n"
          "Total raw size: ~6.6 GB"),
    "Notes": "Built DuckLake with events partitioned by year/month from event_date (parsed from entry_date). FULL lake kept locally; only SAMPLE lake is submitted for grading.",
}

# =============================================================================
# HELPERS
# =============================================================================

def md_table(headers, rows):
    """Build a Markdown table from headers and rows."""
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(["---"] * len(headers)) + " |",
    ]

    for r in rows:
        cells = []
        for v in r:
            s = "" if v is None else str(v)
            s = s.replace("\n", " ").replace("|", "\\|")
            cells.append(s)
        lines.append("| " + " | ".join(cells) + " |")

    return "\n".join(lines)


def connect_to_lake():
    """Connect to DuckDB, load DuckLake, attach the lake (meta + files), and USE the catalog."""
    con = duckdb.connect()

    # INSTALL may fail on the grader environment, so ignore failures.
    try:
        con.execute("INSTALL ducklake;")
    except duckdb.Error:
        pass
    con.execute("LOAD ducklake;")

    con.execute(f"ATTACH 'ducklake:{LAKE_META}' AS {CATALOG} (DATA_PATH '{LAKE_FILES}');")
    con.execute(f"USE {CATALOG};")

    return con


def list_parquet_files_and_size(folder):
    """Count parquet files in the lake folder and calculate total size."""
    file_count = 0
    total_size = 0
    if os.path.exists(folder):
        for root, _, files in os.walk(folder):
            for f in files:
                if f.endswith(".parquet"):
                    file_count += 1
                    total_size += os.path.getsize(os.path.join(root, f))
    return file_count, total_size


# =============================================================================
# QUERIES + REPORT
# =============================================================================

def run_basic_queries_and_build_md(con):
    """
    Run Stage C SQL queries and build the Markdown report:
    - Stage A info (from Excel)
    - lake connection info
    - row counts + date range
    - table schema + NULL counts
    - quality checks (missing sensor_id, duplicate sensors)
    - basic stats + top sensors
    - year/month distribution
    - parquet files count + total size
    - sample rows (LIMIT 5)
    """
    md = []

    md.append(f"# Stage C Report ({'SAMPLE' if USE_SAMPLE else 'FULL'} Lake)")
    md.append("")

    md.append("## Stage A information (from Excel)")
    md.append(md_table(["Field", "Value"], [(k, v) for k, v in STAGE_A_INFO.items()]))
    md.append("")

    md.append("## DuckLake connection")
    md.append(f"- Metadata file: `{LAKE_META}`")
    md.append(f"- Data folder: `{LAKE_FILES}`")
    md.append("")

    md.append("## Dataset overview")
    md.append(
        "The data lake contains traffic measurements collected from urban traffic sensors "
        "in the city of Madrid during 2024. The main table (`events`) stores time-based "
        "traffic observations per sensor, while the `sensors` table provides static "
        "metadata describing each sensor."
    )
    md.append("")

    md.append("## Column descriptions")

    md.append("### events table")
    md.append(
        "- `sensor_id` (BIGINT): Unique identifier of the traffic sensor that generated the measurement.\n"
        "- `entry_date` (TIMESTAMP): Original timestamp of the traffic measurement as recorded in the raw dataset.\n"
        "- `traffic_intensity` (BIGINT): Measured traffic intensity, representing the number of vehicles detected during the measurement interval.\n"
        "- `sensor_occupancy` (BIGINT): Sensor occupancy value, indicating how much of the measurement interval the sensor was occupied by vehicles.\n"
        "- `avg_speed` (BIGINT): Average vehicle speed measured by the sensor during the interval.\n"
        "- `read_error` (VARCHAR): Indicator flag describing whether the measurement contains a sensor reading error.\n"
        "- `original_traffic_intensity` (VARCHAR): Original traffic intensity value before any correction or interpolation was applied.\n"
        "- `is_interpolated` (VARCHAR): Indicator flag specifying whether the traffic measurement was interpolated.\n"
        "- `event_date` (DATE): Parsed date extracted from `entry_date`, used for temporal partitioning of the data lake."
    )
    md.append("")

    md.append("### sensors table")
    md.append(
        "- `id` (BIGINT): Unique identifier of the traffic sensor.\n"
        "- `element_type` (VARCHAR): Type or category of the traffic sensor.\n"
        "- `district` (DOUBLE): Numeric identifier of the administrative district in which the sensor is located.\n"
        "- `internal_code` (VARCHAR): Internal system code associated with the sensor.\n"
        "- `name` (VARCHAR): Human-readable name of the sensor.\n"
        "- `utm_x` (DOUBLE): UTM X coordinate representing the sensor's geographic location.\n"
        "- `utm_y` (DOUBLE): UTM Y coordinate representing the sensor's geographic location.\n"
        "- `longitude` (DOUBLE): Geographic longitude of the sensor location.\n"
        "- `latitude` (DOUBLE): Geographic latitude of the sensor location.\n"
        "- `lanes` (DOUBLE): Number of traffic lanes monitored by the sensor.\n"
        "- `max_speed` (DOUBLE): Maximum permitted speed at the sensor location.\n"
        "- `has_data` (BIGINT): Indicator flag specifying whether the sensor provides traffic data.\n"
        "- `oem_name` (VARCHAR): Name of the sensor manufacturer or OEM.\n"
        "- `max_capacity` (DOUBLE): Maximum traffic capacity supported by the sensor."
    )
    md.append("")

    # 1) Row counts
    events_total = con.execute(f"SELECT COUNT(*) FROM {EVENTS_TABLE};").fetchone()[0]
    sensors_total = con.execute(f"SELECT COUNT(*) FROM {SENSORS_TABLE};").fetchone()[0]
    md.append("## Row counts")
    md.append(md_table(["Table", "Rows"], [
        (EVENTS_TABLE, f"{events_total:,}"),
        (SENSORS_TABLE, f"{sensors_total:,}")
    ]))
    md.append("")

    # 2) Date range in events (requires event_date)
    md.append("## Date range in events")
    try:
        mn, mx = con.execute(f"SELECT MIN(event_date), MAX(event_date) FROM {EVENTS_TABLE};").fetchone()
        md.append(f"- From: **{mn}**")
        md.append(f"- To: **{mx}**")
    except duckdb.Error:
        md.append("_Could not compute date range (event_date missing)._")
    md.append("")

    # 3) Schema (column names + types)
    md.append("## Schema and data types")
    events_schema = con.execute(f"""
        SELECT column_name, data_type
        FROM information_schema.columns
        WHERE table_name = '{EVENTS_TABLE}'
        ORDER BY ordinal_position;
    """).fetchall()
    sensors_schema = con.execute(f"""
        SELECT column_name, data_type
        FROM information_schema.columns
        WHERE table_name = '{SENSORS_TABLE}'
        ORDER BY ordinal_position;
    """).fetchall()

    md.append(f"### `{EVENTS_TABLE}`")
    md.append(f"- Total columns: **{len(events_schema)}**")
    md.append(md_table(["Column", "Type"], events_schema))
    md.append("")
    md.append(f"### `{SENSORS_TABLE}`")
    md.append(f"- Total columns: **{len(sensors_schema)}**")
    md.append(md_table(["Column", "Type"], sensors_schema))
    md.append("")

    # 4) NULL counts for ALL columns (SQL)
    md.append("## NULL counts per column (SQL)")

    md.append(f"### `{EVENTS_TABLE}`")
    event_cols = [c for c, _ in events_schema]
    exprs = [f'SUM("{c}" IS NULL)::BIGINT AS "{c}"' for c in event_cols]
    row = con.execute(f"SELECT {', '.join(exprs)} FROM {EVENTS_TABLE};").fetchone()
    md.append(md_table(["Column", "NULL count"], [(event_cols[i], int(row[i])) for i in range(len(event_cols))]))
    md.append("")

    md.append(f"### `{SENSORS_TABLE}`")
    sensor_cols = [c for c, _ in sensors_schema]
    exprs = [f'SUM("{c}" IS NULL)::BIGINT AS "{c}"' for c in sensor_cols]
    row = con.execute(f"SELECT {', '.join(exprs)} FROM {SENSORS_TABLE};").fetchone()
    md.append(md_table(["Column", "NULL count"], [(sensor_cols[i], int(row[i])) for i in range(len(sensor_cols))]))
    md.append("")

    # A) Data quality: events.sensor_id must exist in sensors.id
    md.append("## Data quality checks")

    try:
        missing_cnt = con.execute(f"""
            SELECT COUNT(*)
            FROM {EVENTS_TABLE} e
            LEFT JOIN {SENSORS_TABLE} s ON e.sensor_id = s.id
            WHERE s.id IS NULL;
        """).fetchone()[0]

        md.append(f"- Events rows with sensor_id not found in `{SENSORS_TABLE}`: **{missing_cnt:,}**")

        top_missing = con.execute(f"""
            SELECT e.sensor_id, COUNT(*) AS cnt
            FROM {EVENTS_TABLE} e
            LEFT JOIN {SENSORS_TABLE} s ON e.sensor_id = s.id
            WHERE s.id IS NULL
            GROUP BY e.sensor_id
            ORDER BY cnt DESC
            LIMIT 10;
        """).fetchall()

        md.append("")
        md.append("Top missing sensor_id values:")
        md.append(md_table(["sensor_id", "count"], [(sid, f"{cnt:,}") for sid, cnt in top_missing]))
    except duckdb.Error:
        md.append("_Could not run sensor_id integrity check (missing columns/tables)._")
    md.append("")

    # B) Events flags: read_error / is_interpolated (percentages)
    md.append("## Events quality summary")

    try:
        total, err_rows, err_pct = con.execute(f"""
            SELECT
              COUNT(*) AS total,
              SUM(read_error IS TRUE)::BIGINT AS error_rows,
              ROUND(100.0 * SUM(read_error IS TRUE)::DOUBLE / COUNT(*), 3) AS error_pct
            FROM {EVENTS_TABLE};
        """).fetchone()
        md.append(f"- read_error = TRUE: **{err_rows:,} / {total:,}** (**{err_pct}%**)")
    except duckdb.Error:
        md.append("- read_error column not found (skipped).")

    try:
        total, interp_rows, interp_pct = con.execute(f"""
            SELECT
              COUNT(*) AS total,
              SUM(is_interpolated IS TRUE)::BIGINT AS interp_rows,
              ROUND(100.0 * SUM(is_interpolated IS TRUE)::DOUBLE / COUNT(*), 3) AS interp_pct
            FROM {EVENTS_TABLE};
        """).fetchone()
        md.append(f"- is_interpolated = TRUE: **{interp_rows:,} / {total:,}** (**{interp_pct}%**)")
    except duckdb.Error:
        md.append("- is_interpolated column not found (skipped).")
    md.append("")

    # C) Basic numeric stats (only if columns exist)
    md.append("## Basic statistics (events)")

    def _has_col(col_name: str) -> bool:
        return col_name in set(event_cols)

    # avg_speed stats
    if _has_col("avg_speed"):
        try:
            mn_s, av_s, mx_s = con.execute(f"""
                SELECT MIN(avg_speed), AVG(avg_speed), MAX(avg_speed)
                FROM {EVENTS_TABLE}
                WHERE avg_speed IS NOT NULL;
            """).fetchone()
            md.append(f"- avg_speed: min={mn_s}, avg={av_s}, max={mx_s}")
        except duckdb.Error:
            md.append("- avg_speed stats failed (skipped).")

    # traffic_intensity stats
    if _has_col("traffic_intensity"):
        try:
            mn_t, av_t, mx_t = con.execute(f"""
                SELECT MIN(traffic_intensity), AVG(traffic_intensity), MAX(traffic_intensity)
                FROM {EVENTS_TABLE}
                WHERE traffic_intensity IS NOT NULL;
            """).fetchone()
            md.append(f"- traffic_intensity: min={mn_t}, avg={av_t}, max={mx_t}")
        except duckdb.Error:
            md.append("- traffic_intensity stats failed (skipped).")

    # sensor_occupancy stats
    if _has_col("sensor_occupancy"):
        try:
            mn_o, av_o, mx_o = con.execute(f"""
                SELECT MIN(sensor_occupancy), AVG(sensor_occupancy), MAX(sensor_occupancy)
                FROM {EVENTS_TABLE}
                WHERE sensor_occupancy IS NOT NULL;
            """).fetchone()
            md.append(f"- sensor_occupancy: min={mn_o}, avg={av_o}, max={mx_o}")
        except duckdb.Error:
            md.append("- sensor_occupancy stats failed (skipped).")

    md.append("")

    # D) Top sensors by number of events
    md.append("## Top sensors by number of events")
    try:
        top_sensors = con.execute(f"""
            SELECT sensor_id, COUNT(*) AS cnt
            FROM {EVENTS_TABLE}
            GROUP BY sensor_id
            ORDER BY cnt DESC
            LIMIT 10;
        """).fetchall()
        md.append(md_table(["sensor_id", "events_count"], [(sid, f"{cnt:,}") for sid, cnt in top_sensors]))
    except duckdb.Error:
        md.append("_Could not compute top sensors (sensor_id missing)._")
    md.append("")

    # E) Sensors integrity: duplicate IDs
    md.append("## Sensors integrity checks")
    try:
        dup = con.execute(f"""
            SELECT id, COUNT(*) AS cnt
            FROM {SENSORS_TABLE}
            GROUP BY id
            HAVING COUNT(*) > 1
            ORDER BY cnt DESC
            LIMIT 10;
        """).fetchall()

        if dup:
            md.append("Duplicate sensor IDs found (top 10):")
            md.append(md_table(["id", "count"], [(i, f"{c:,}") for i, c in dup]))
        else:
            md.append("No duplicate sensor IDs found.")
    except duckdb.Error:
        md.append("_Could not check duplicates (id missing)._")
    md.append("")

    # 5) Distribution by year/month (requires event_date)
    md.append("## Events distribution by year/month")
    try:
        dist = con.execute(f"""
            SELECT year(event_date) AS year, month(event_date) AS month, COUNT(*) AS cnt
            FROM {EVENTS_TABLE}
            GROUP BY 1,2
            ORDER BY 1,2;
        """).fetchall()
        md.append(md_table(["Year", "Month", "Rows"], [(y, f"{m:02d}", f"{c:,}") for y, m, c in dist]))
    except duckdb.Error:
        md.append("_Could not compute distribution (event_date missing)._")
    md.append("")

    # 6) Parquet files stats (from filesystem)
    md.append("## DuckLake files (.files folder)")
    file_count, total_bytes = list_parquet_files_and_size(LAKE_FILES)
    md.append(f"- Parquet files: **{file_count:,}**")
    md.append(f"- Total size: **{(total_bytes / (1024 * 1024)):.2f} MB**")
    md.append("")

    # 7)DuckLake metadata: list Parquet files (events + sensors)
    md.append("## DuckLake metadata – Parquet files")

    md.append(
        "This section lists Parquet files as reported by the DuckLake metadata using DuckDB. "
        "All file paths are relative to the DuckLake data directory."
    )
    md.append("")

    # ---- events table files (partitioned) ----
    md.append("### events table (partitioned by year/month)")
    md.append(
        "The `events` table is the main fact table and is stored in multiple Parquet files "
        "partitioned by year and month.We will just show 5 files from all the files"
    )
    md.append("")

    events_files = con.execute(f"""
        SELECT DISTINCT file_name
        FROM parquet_metadata('{LAKE_FILES}/**/*.parquet')
        WHERE file_name LIKE '%\\year=%'
        ORDER BY file_name
        LIMIT 5;
    """).fetchall()

    md.append(md_table(
        ["Relative file path"],
        [(f[0],) for f in events_files]
    ))
    md.append("")

    md.append(
        "_Note: Only a subset of files is shown above for readability._"
    )
    md.append("")

    # ---- sensors table files (non-partitioned) ----
    md.append("### sensors table (non-partitioned)")
    md.append(
        "The `sensors` table is a small dimension table without a time attribute. "
        "It is stored in a small number of Parquet files without partitioning."
        "We will just show 5 files from all the files."
    )
    md.append("")

    sensors_files = con.execute(f"""
        SELECT DISTINCT file_name
        FROM parquet_metadata('{LAKE_FILES}/**/*.parquet')
        WHERE file_name NOT LIKE 'year=%'
        ORDER BY file_name
        LIMIT 5;
    """).fetchall()

    md.append(md_table(
        ["Relative file path"],
        [(f[0],) for f in sensors_files]
    ))
    md.append("")

    # 8) Sample rows
    md.append("## Sample rows (LIMIT 10)")

    events_sample = con.execute(f"SELECT * FROM {EVENTS_TABLE} LIMIT 10;").fetchall()
    events_cols_hdr = [d[0] for d in con.execute(f"SELECT * FROM {EVENTS_TABLE} LIMIT 1;").description]
    md.append(f"### `{EVENTS_TABLE}`")
    md.append(md_table(events_cols_hdr, events_sample))
    md.append("")

    sensors_sample = con.execute(f"SELECT * FROM {SENSORS_TABLE} LIMIT 10;").fetchall()
    sensors_cols_hdr = [d[0] for d in con.execute(f"SELECT * FROM {SENSORS_TABLE} LIMIT 1;").description]
    md.append(f"### `{SENSORS_TABLE}`")
    md.append(md_table(sensors_cols_hdr, sensors_sample))
    md.append("")

    return "\n".join(md)

# =============================================================================
# MAIN
# =============================================================================

def main():
    """
    Program entry point:
    - check lake files exist (meta file + .files folder)
    - connect to DuckLake
    - generate the Markdown report
    - save it to OUT_MD
    - close the connection
    """
    if not os.path.exists(LAKE_META) or not os.path.isdir(LAKE_FILES):
        print(f"ERROR: Lake files not found: {LAKE_META} / {LAKE_FILES}")
        print("Please run stage B first (or make sure you are in the correct folder).")
        return

    con = None
    try:
        print("Connecting to Data Lake...")
        con = connect_to_lake()
        print("Connected.")

        report_md = run_basic_queries_and_build_md(con)
        Path(OUT_MD).write_text(report_md, encoding="utf-8")

        print("\nStage C completed successfully")
        print(f"Report written to: {OUT_MD}")

    except (duckdb.Error, OSError) as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()

    finally:
        if con:
            con.close()
            print("Connection closed.")

if __name__ == "__main__":
    main()