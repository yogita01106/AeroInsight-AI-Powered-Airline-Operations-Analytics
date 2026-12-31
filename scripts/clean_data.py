import pandas as pd
import numpy as np
import re
from validate_data import validate_data
from config import (
    RAW_DIR,
    PROCESSED_DIR,
    REPORTS_DIR,
    REQUIRED_COLUMNS,
    generate_months
)

def to_snake_case(name):
    name = re.sub(
        r"([A-Z]+)([A-Z][a-z])",
        r"\1_\2",
        name
    )

    name = re.sub(
        r"([a-z0-9])([A-Z])",
        r"\1_\2",
        name
    )

    return name.lower()

def standardise_data(df):

    # Rename columns
    df = df.rename(columns=to_snake_case)

    df = df.rename(columns={
        "dayof_month": "day_of_month"
    })

    # Convert flight date
    df["flight_date"] = pd.to_datetime(
        df["flight_date"],
        format="%Y-%m-%d",
        errors="raise"
    )

    # Integer columns
    integer_types = {
        "year": "int16",
        "quarter": "int8",
        "month": "int8",
        "day_of_month": "int8",
        "day_of_week": "int8",
        "dot_id_reporting_airline": "int32",
        "origin_airport_id": "int32",
        "dest_airport_id": "int32"
    }

    for col, dtype in integer_types.items():

        limits = np.iinfo(dtype)

        assert df[col].notna().all(), col
        assert df[col].mod(1).eq(0).all(), col

        assert df[col].between(
            limits.min,
            limits.max
        ).all(), col

        df[col] = df[col].astype(dtype)

    # Binary columns
    binary_columns = [
        "cancelled",
        "diverted",
        "dep_del15",
        "arr_del15",
        "div_reached_dest"
    ]

    for col in binary_columns:

        assert df[col].dropna().isin([0, 1]).all(), col

        df[col] = df[col].astype("Int8")

    # Flight number
    df["flight_number_reporting_airline"] = (
        df["flight_number_reporting_airline"]
        .astype("string")
    )

    # Categorical columns
    categorical_columns = [
        "reporting_airline",
        "iata_code_reporting_airline",
        "tail_number",
        "origin",
        "origin_city_name",
        "origin_state",
        "origin_state_name",
        "dest",
        "dest_city_name",
        "dest_state",
        "dest_state_name",
        "dep_time_blk",
        "arr_time_blk",
        "cancellation_code"
    ]

    for col in categorical_columns:
        df[col] = df[col].astype("category")

    # Numerical columns
    numerical_columns = [
        "dep_delay",
        "dep_delay_minutes",
        "arr_delay",
        "arr_delay_minutes",
        "taxi_in",
        "taxi_out",
        "distance",
        "air_time",
        "crs_elapsed_time",
        "actual_elapsed_time",
        "carrier_delay",
        "weather_delay",
        "nas_delay",
        "security_delay",
        "late_aircraft_delay",
        "div_arr_delay"
    ]

    for col in numerical_columns:

        converted = df[col].astype("float32")

        if np.array_equal(
            df[col].to_numpy(),
            converted.to_numpy(),
            equal_nan=True
        ):
            df[col] = converted

    return df

def hhmm_to_minutes(series):

    values = series.dropna()

    valid = (
        values.mod(1).eq(0) &
        values.ge(0) &
        (
            values.eq(2400) |
            (
                values.lt(2400) &
                values.mod(100).lt(60)
            )
        )
    )

    if not valid.all():
        raise ValueError(
            f"Invalid HHMM values in {series.name}"
        )

    hours = series // 100
    minutes = series % 100

    return (hours * 60 + minutes).astype("Int16")

def engineer_features(df):

    # Flight timings
    time_columns = [
        "crs_dep_time",
        "dep_time",
        "crs_arr_time",
        "arr_time"
    ]

    for col in time_columns:

        df[f"{col}_minutes"] = hhmm_to_minutes(
            df[col]
        )

        df[col] = df[col].astype("Int16")

    # Route
    df["route"] = (
        df["origin"].astype("string") +
        "-" +
        df["dest"].astype("string")
    ).astype("category")

    # Season
    season_mapping = {
        12: "Winter", 1: "Winter", 2: "Winter",
        3: "Spring", 4: "Spring", 5: "Spring",
        6: "Summer", 7: "Summer", 8: "Summer",
        9: "Autumn", 10: "Autumn", 11: "Autumn"
    }

    df["season"] = (
        df["month"]
        .map(season_mapping)
        .astype("category")
    )

    # Weekend
    df["is_weekend"] = (
        df["day_of_week"].isin([6, 7])
    ).astype("int8")

    # Scheduled hours
    df["scheduled_departure_hour"] = (
        (df["crs_dep_time_minutes"] % 1440) // 60
    ).astype("Int8")

    df["scheduled_arrival_hour"] = (
        (df["crs_arr_time_minutes"] % 1440) // 60
    ).astype("Int8")

    # Departure period
    df["departure_period"] = pd.cut(
        df["scheduled_departure_hour"],
        bins=[0, 6, 12, 18, 24],
        labels=[
            "Night",
            "Morning",
            "Afternoon",
            "Evening"
        ],
        right=False
    )

    # Flight status
    regular = (
        df["cancelled"].eq(0) &
        df["diverted"].eq(0)
    )

    conditions = [
        df["cancelled"].eq(1),
        df["diverted"].eq(1),
        regular & df["arr_delay"].ge(15),
        regular & df["arr_delay"].lt(15)
    ]

    choices = [
        "Cancelled",
        "Diverted",
        "Delayed",
        "On Time"
    ]

    df["flight_status"] = pd.Categorical(
        np.select(
            [
                c.fillna(False).to_numpy(dtype=bool)
                for c in conditions
            ],
            choices,
            default="Unknown"
        )
    )

    # Delay severity
    df["delay_severity"] = pd.cut(
        df["arr_delay"],
        bins=[
            -np.inf, 0, 15, 30,
            60, 120, np.inf
        ],
        labels=[
            "Early",
            "On Time",
            "Minor",
            "Moderate",
            "Severe",
            "Extreme"
        ],
        right=False
    )

    # Cancellation reason
    cancellation_mapping = {
        "A": "Carrier",
        "B": "Weather",
        "C": "National Aviation System",
        "D": "Security"
    }

    df["cancellation_reason"] = (
        df["cancellation_code"]
        .map(cancellation_mapping)
        .astype("category")
    )

    # Distance category
    df["distance_category"] = pd.cut(
        df["distance"],
        bins=[0, 500, 1500, 3000, np.inf],
        labels=[
            "Short",
            "Medium",
            "Long",
            "Very Long"
        ],
        right=False
    )

    # Delay recovery
    df["delay_recovery_minutes"] = (
        df["dep_delay"] - df["arr_delay"]
    ).astype("float32")

    return df

def calculate_kpis(df):

    cancelled = df["Cancelled"].eq(1)
    diverted = df["Diverted"].eq(1)

    eligible = (
        df["Cancelled"].eq(0) &
        df["Diverted"].eq(0) &
        df["ArrDelay"].notna()
    )

    delayed = eligible & df["ArrDelay"].ge(15)
    on_time = eligible & df["ArrDelay"].lt(15)
    unknown = (
    df["Cancelled"].eq(0) &
    df["Diverted"].eq(0) &
    df["ArrDelay"].isna()
    )

    return {
    "Cancelled": int(cancelled.sum()),
    "Diverted": int(diverted.sum()),
    "Delayed": int(delayed.sum()),
    "On Time": int(on_time.sum()),
    "Unknown": int(unknown.sum())
    }

def clean_month(year, month):

    filename = f"flights_{year}_{month:02d}"

    raw_path = RAW_DIR / f"{filename}.csv"

    processed_path = (
        PROCESSED_DIR / f"{filename}.parquet"
    )

    print(f"\nProcessing: {filename}")

    # Load raw data
    df = pd.read_csv(
        raw_path,
        usecols=REQUIRED_COLUMNS,
        dtype={
            "Flight_Number_Reporting_Airline": "string"
        },
        low_memory=False
    )

    initial_rows = len(df)

    assert initial_rows > 0

    # Validate expected month
    assert df["Year"].eq(year).all()
    assert df["Month"].eq(month).all()

    # Calculate original KPIs
    original_kpis = calculate_kpis(df)

    # Clean data
    df = standardise_data(df)

    # Create features
    df = engineer_features(df)

    # Run validation checks
    report = validate_data(df)

    report.to_csv(
        REPORTS_DIR / f"{filename}_validation.csv",
        index=False
    )

    if report["status"].eq("WARNING").any():

        print("Data quality warnings:")

        print(
            report[report["status"] == "WARNING"]
        )

    if report["status"].eq("REVIEW").any():

        print(
            report[report["status"] == "REVIEW"]
        )

        raise ValueError("Data validation requires review")

    # Reconcile KPIs
    actual_kpis = (
        df["flight_status"]
        .value_counts()
        .to_dict()
    )

    for status, count in original_kpis.items():

        assert actual_kpis.get(status, 0) == count

    # Final checks
    assert len(df) == initial_rows
    assert df.shape[1] == 64
    assert df.columns.is_unique
    assert (
    df["flight_status"].eq("Unknown").sum()
    == original_kpis["Unknown"]
    )

    assert sum(original_kpis.values()) == initial_rows

    # Save processed data
    temp_path = processed_path.with_suffix(".parquet.tmp")

    df.to_parquet(
        temp_path,
        engine="pyarrow",
        compression="snappy",
        index=False
    )

    temp_path.replace(processed_path)

    print("Rows:", len(df))
    print("Columns:", df.shape[1])
    print("Saved:", processed_path.name)

    return {
        "year": year,
        "month": month,
        "rows": len(df),
        "columns": df.shape[1],
        "cancelled": original_kpis["Cancelled"],
        "diverted": original_kpis["Diverted"],
        "delayed": original_kpis["Delayed"],
        "on_time": original_kpis["On Time"],
        "unknown": original_kpis["Unknown"],

        "warning_checks": int(
            report["status"].eq("WARNING").sum()
        ),
        "status": "success"

    }

if __name__ == "__main__":

    results = []

    for year, month in generate_months():

        try:

            result = clean_month(year, month)

            results.append(result)

        except Exception as e:

            print(f"Failed: {year}-{month:02d}")
            print(e)

            results.append({
                "year": year,
                "month": month,
                "status": "failed",
                "error": str(e)
            })

    summary = pd.DataFrame(results)

    summary.to_csv(
        REPORTS_DIR / "cleaning_summary.csv",
        index=False
    )

    print("\nProcessing Summary:")
    print(summary["status"].value_counts())