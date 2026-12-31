import pandas as pd

def validate_data(df):

    validation_results = []

    warning_checks = {
        "Delay cause total mismatch",
        "Delayed flight with incomplete cause information",
        "Regular arrival without arrival delay",
        "Unknown flight status"
    }

    def record_check(name, violations):

        violations = violations.astype("boolean")

        count = int(violations.sum())
        unknown = int(violations.isna().sum())

        if count == 0 and unknown == 0:
            status = "PASS"

        elif name in warning_checks and unknown == 0:
            status = "WARNING"

        else:
            status = "REVIEW"

        validation_results.append({
            "check": name,
            "affected_records": count,
            "unknown_records": unknown,
            "status": status
        })

    cancelled = df["cancelled"].eq(1)
    diverted = df["diverted"].eq(1)

    regular_arrival = ~cancelled & ~diverted

    record_check(
        "Cancelled flight without cancellation reason",
        cancelled & df["cancellation_code"].isna()
    )

    record_check(
        "Non-cancelled flight with cancellation reason",
        ~cancelled & df["cancellation_code"].notna()
    )

    record_check(
        "Invalid cancellation code",
        df["cancellation_code"].notna() &
        ~df["cancellation_code"].isin(["A", "B", "C", "D"])
    )

    record_check(
        "Flight both cancelled and diverted",
        cancelled & diverted
    )

    record_check(
    "Regular arrival without arrival delay",
    regular_arrival & df["arr_delay"].isna()
    )

    record_check(
        "Cancelled flight with standard arrival delay",
        cancelled & df["arr_delay"].notna()
    )

    record_check(
        "Diverted flight with standard arrival delay",
        diverted & df["arr_delay"].notna()
    )
    reached_destination = (
    df["div_reached_dest"].eq(1).fillna(False)
    )

    record_check(
        "Diverted flight without destination status",
        diverted & df["div_reached_dest"].isna()
    )

    record_check(
        "Non-diverted flight with diversion status",
        ~diverted & df["div_reached_dest"].notna()
    )

    record_check(
        "Diverted flight reaching destination without delay",
        diverted & reached_destination &
        df["div_arr_delay"].isna()
    )

    record_check(
        "Unexpected diversion arrival delay",
        ~(diverted & reached_destination) &
        df["div_arr_delay"].notna()
    )
    record_check(
    "Year mismatch",
    df["year"] != df["flight_date"].dt.year
    )

    record_check(
        "Month mismatch",
        df["month"] != df["flight_date"].dt.month
    )

    record_check(
        "Quarter mismatch",
        df["quarter"] != df["flight_date"].dt.quarter
    )

    record_check(
        "Day of month mismatch",
        df["day_of_month"] != df["flight_date"].dt.day
    )

    record_check(
        "Day of week mismatch",
        df["day_of_week"] !=
        (df["flight_date"].dt.day_of_week + 1)
    )

    for prefix in ["arr", "dep"]:

        delay = df[f"{prefix}_delay"]
        minutes = df[f"{prefix}_delay_minutes"]
        flag = df[f"{prefix}_del15"]

        valid = delay.notna()

        record_check(
            f"{prefix}: delay missingness mismatch",
            (delay.isna() != minutes.isna()) |
            (delay.isna() != flag.isna())
        )

        record_check(
            f"{prefix}: positive delay mismatch",
            valid & minutes.ne(delay.clip(lower=0))
        )

        record_check(
            f"{prefix}: delay flag mismatch",
            valid &
            flag.ne(delay.ge(15)).fillna(False)
        )

    cause_columns = [
    "carrier_delay",
    "weather_delay",
    "nas_delay",
    "security_delay",
    "late_aircraft_delay"
    ]

    significantly_delayed = (
        df["arr_del15"].eq(1).fillna(False)
    )

    all_causes_available = (
        df[cause_columns].notna().all(axis=1)
    )

    any_causes_available = (
        df[cause_columns].notna().any(axis=1)
    )

    record_check(
        "Delayed flight with incomplete cause information",
        significantly_delayed & ~all_causes_available
    )

    record_check(
        "Unexpected delay cause information",
        ~significantly_delayed & any_causes_available
    )

    record_check(
        "Negative delay cause minutes",
        df[cause_columns].lt(0).any(axis=1)
    )

    cause_total = df[cause_columns].sum(
    axis=1,
    min_count=5
    )

    difference = (
        cause_total - df["arr_delay_minutes"]
    ).abs()

    record_check(
        "Delay cause total mismatch",
        all_causes_available & difference.gt(0.01)
    )

    candidate_key = [
    "flight_date",
    "reporting_airline",
    "flight_number_reporting_airline",
    "origin",
    "dest",
    "crs_dep_time"
    ]

    record_check(
        "Exact duplicate records",
        df.duplicated()
    )

    record_check(
        "Candidate business key duplicates",
        df.duplicated(subset=candidate_key)
    )

    record_check(
    "Missing route",
    df["route"].isna()
    )

    record_check(
        "Missing season",
        df["season"].isna()
    )

    record_check(
        "Missing departure period",
        df["departure_period"].isna()
    )

    record_check(
        "Unknown flight status",
        df["flight_status"].eq("Unknown")
    )

    record_check(
        "Invalid scheduled departure hour",
        ~df["scheduled_departure_hour"].between(0, 23)
    )

    record_check(
        "Unexpected missing delay severity",
        df["arr_delay"].notna() &
        df["delay_severity"].isna()
    )

    record_check(
        "Missing operational flags",
        df[["cancelled", "diverted"]].isna().any(axis=1)
    )

    return pd.DataFrame(validation_results)