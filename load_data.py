"""
Build the UK National Rail warehouse (DuckDB) from railway_clean.csv.

Creates the same tables the team built in SQL Server:
  clean_railway_journeys  (the clean flat table)
  dim_date, dim_station, dim_ticket_payment, dim_journey_status
  fact_journeys           (one row per ticket, 31,653 rows)

Run once:  python load_data.py
Output:    railway_warehouse.duckdb (next to this file)
The Streamlit app builds it automatically if it is missing.
"""

from pathlib import Path

import duckdb
import pandas as pd

HERE = Path(__file__).resolve().parent
CSV_PATH = HERE / "railway_clean.csv"
DB_PATH = HERE / "railway_warehouse.duckdb"

HUB_STATIONS = [
    "Birmingham New Street", "Liverpool Lime Street", "London Euston",
    "London Kings Cross", "London Paddington", "London St Pancras",
    "Manchester Piccadilly", "Reading", "York",
]


def load_clean() -> pd.DataFrame:
    df = pd.read_csv(CSV_PATH)
    df = df.rename(columns={
        "Transaction ID": "transaction_id",
        "Date of Purchase": "date_of_purchase",
        "Time of Purchase": "time_of_purchase",
        "Purchase Type": "purchase_type",
        "Payment Method": "payment_method",
        "Railcard": "railcard",
        "Ticket Class": "ticket_class",
        "Ticket Type": "ticket_type",
        "Price": "price",
        "Departure Station": "departure_station",
        "Arrival Destination": "arrival_destination",
        "Date of Journey": "date_of_journey",
        "Departure Time": "departure_time",
        "Arrival Time": "arrival_time",
        "Actual Arrival Time": "actual_arrival_time",
        "Journey Status": "journey_status",
        "Reason for Delay": "reason_for_delay",
        "Refund Request": "refund_request",
        "Delay (Minutes)": "delay_minutes",
        "Journey Duration (Minutes)": "scheduled_duration_minutes",
        "Days in Advance": "lead_time_days",
        "Journey Route": "journey_route",
    })
    df = df[[
        "transaction_id", "date_of_purchase", "time_of_purchase", "purchase_type",
        "payment_method", "railcard", "ticket_class", "ticket_type", "price",
        "departure_station", "arrival_destination", "date_of_journey",
        "departure_time", "arrival_time", "actual_arrival_time", "journey_status",
        "reason_for_delay", "refund_request", "lead_time_days",
        "scheduled_duration_minutes", "delay_minutes", "journey_route",
    ]]
    # same cleaning rules as SQL_Pipeline/02_data_cleaning.sql
    df["railcard"] = df["railcard"].fillna("None").replace("", "None")
    df["reason_for_delay"] = df["reason_for_delay"].fillna("None / No Delay").replace("", "None / No Delay")
    df["actual_arrival_time"] = df["actual_arrival_time"].where(df["actual_arrival_time"].notna(), None)
    df["delay_minutes"] = df["delay_minutes"].astype("Int64")
    return df


def build(db_path: Path = DB_PATH) -> Path:
    clean = load_clean()
    con = duckdb.connect(str(db_path))
    con.register("clean_df", clean)

    con.execute("""
        CREATE OR REPLACE TABLE clean_railway_journeys AS
        SELECT
            transaction_id,
            date_of_purchase::DATE          AS date_of_purchase,
            time_of_purchase::TIME          AS time_of_purchase,
            purchase_type, payment_method, railcard, ticket_class, ticket_type,
            price::DECIMAL(10,2)            AS price,
            departure_station, arrival_destination,
            date_of_journey::DATE           AS date_of_journey,
            departure_time::TIME            AS departure_time,
            arrival_time::TIME              AS arrival_time,
            actual_arrival_time::TIME       AS actual_arrival_time,
            journey_status, reason_for_delay, refund_request,
            lead_time_days::INT             AS lead_time_days,
            scheduled_duration_minutes::INT AS scheduled_duration_minutes,
            delay_minutes::INT              AS delay_minutes,
            journey_route
        FROM clean_df
    """)

    # dim_date: one row per day, 2023-12-01 .. 2024-05-31 (same as the T-SQL script)
    con.execute("""
        CREATE OR REPLACE TABLE dim_date AS
        SELECT
            (year(d) * 10000 + month(d) * 100 + day(d))::INT AS date_key,
            d::DATE                          AS full_date,
            year(d)::INT                     AS year_num,
            quarter(d)::INT                  AS quarter_num,
            'Q' || quarter(d)::VARCHAR       AS quarter_name,
            month(d)::INT                    AS month_num,
            monthname(d)                     AS month_name,
            year(d) || '-' || lpad(month(d)::VARCHAR, 2, '0') AS month_year,
            day(d)::INT                      AS day_num,
            dayname(d)                       AS day_name,
            dayofweek(d)::INT                AS day_of_week,
            CASE WHEN dayname(d) IN ('Saturday', 'Sunday') THEN 1 ELSE 0 END AS is_weekend
        FROM range(DATE '2023-12-01', DATE '2024-06-01', INTERVAL 1 DAY) t(d)
    """)

    con.execute("""
        CREATE OR REPLACE TABLE dim_station AS
        SELECT
            row_number() OVER (ORDER BY station_name)::INT AS station_key,
            station_name,
            CASE WHEN station_name IN ({hubs}) THEN 1 ELSE 0 END AS is_hub_station
        FROM (
            SELECT DISTINCT departure_station AS station_name FROM clean_railway_journeys
            UNION
            SELECT DISTINCT arrival_destination FROM clean_railway_journeys
        ) s
    """.format(hubs=", ".join(f"'{h}'" for h in HUB_STATIONS)))

    con.execute("""
        CREATE OR REPLACE TABLE dim_ticket_payment AS
        SELECT
            row_number() OVER (ORDER BY purchase_type, payment_method, railcard,
                                       ticket_class, ticket_type)::INT AS ticket_payment_key,
            purchase_type, payment_method, railcard, ticket_class, ticket_type
        FROM (
            SELECT DISTINCT purchase_type, payment_method, railcard, ticket_class, ticket_type
            FROM clean_railway_journeys
        ) t
    """)

    con.execute("""
        CREATE OR REPLACE TABLE dim_journey_status AS
        SELECT
            row_number() OVER (ORDER BY journey_status, reason_for_delay,
                                       refund_request)::INT AS journey_status_key,
            journey_status, reason_for_delay, refund_request
        FROM (
            SELECT DISTINCT journey_status, reason_for_delay, refund_request
            FROM clean_railway_journeys
        ) s
    """)

    con.execute("""
        CREATE OR REPLACE TABLE fact_journeys AS
        SELECT
            row_number() OVER (ORDER BY c.transaction_id)::INT AS journey_key,
            c.transaction_id,
            (year(c.date_of_purchase) * 10000 + month(c.date_of_purchase) * 100
                + day(c.date_of_purchase))::INT AS purchase_date_key,
            (year(c.date_of_journey) * 10000 + month(c.date_of_journey) * 100
                + day(c.date_of_journey))::INT AS journey_date_key,
            dep.station_key  AS departure_station_key,
            arr.station_key  AS arrival_station_key,
            tp.ticket_payment_key,
            js.journey_status_key,
            c.departure_time, c.arrival_time, c.actual_arrival_time,
            c.price,
            c.lead_time_days, c.scheduled_duration_minutes, c.delay_minutes,
            CASE WHEN c.journey_status = 'Delayed'   THEN 1 ELSE 0 END AS is_delayed,
            CASE WHEN c.journey_status = 'Cancelled' THEN 1 ELSE 0 END AS is_cancelled,
            CASE WHEN c.refund_request = 'Yes'       THEN 1 ELSE 0 END AS is_refunded
        FROM clean_railway_journeys c
        JOIN dim_station dep ON c.departure_station = dep.station_name
        JOIN dim_station arr ON c.arrival_destination = arr.station_name
        JOIN dim_ticket_payment tp
            ON  c.purchase_type  = tp.purchase_type
            AND c.payment_method = tp.payment_method
            AND c.railcard       = tp.railcard
            AND c.ticket_class   = tp.ticket_class
            AND c.ticket_type    = tp.ticket_type
        JOIN dim_journey_status js
            ON  c.journey_status   = js.journey_status
            AND c.reason_for_delay = js.reason_for_delay
            AND c.refund_request   = js.refund_request
    """)

    # the same integrity checks as SQL_Pipeline/03_star_schema_dwh.sql
    checks = con.execute("""
        SELECT 'dim_date' AS table_name, COUNT(*) AS row_count FROM dim_date
        UNION ALL SELECT 'dim_station', COUNT(*) FROM dim_station
        UNION ALL SELECT 'dim_ticket_payment', COUNT(*) FROM dim_ticket_payment
        UNION ALL SELECT 'dim_journey_status', COUNT(*) FROM dim_journey_status
        UNION ALL SELECT 'fact_journeys', COUNT(*) FROM fact_journeys
        UNION ALL SELECT 'clean_railway_journeys', COUNT(*) FROM clean_railway_journeys
    """).df()
    integrity = con.execute("""
        SELECT
            COUNT(*) AS total_fact_rows,
            SUM(price) AS total_fact_revenue,
            SUM(is_delayed) AS total_delayed_trips,
            SUM(is_cancelled) AS total_cancelled_trips,
            SUM(is_refunded) AS total_refunded_trips,
            CASE WHEN COUNT(*) = 31653 THEN 'PASSED' ELSE 'FAILED' END AS model_integrity_check
        FROM fact_journeys
    """).df()
    con.close()
    print(checks.to_string(index=False))
    print()
    print(integrity.to_string(index=False))
    print(f"\nWarehouse written to {db_path}")
    return db_path


if __name__ == "__main__":
    build()
