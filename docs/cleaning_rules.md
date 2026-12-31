# AeroInsight — Data Cleaning Rules

**Version:** 1.0

**Validation dataset:** January 2025 BTS flight records

## Column Selection

- Retain the 49 attributes identified during data profiling.
- Preserve the original raw CSV files.
- Exclude the redundant Flights column after verifying its values.
- Exclude empty unnamed columns after validation.

## Standardisation

- Convert column names to snake_case.
- Convert flight dates to datetime format.
- Store identifiers using appropriate integer or string types.
- Store binary indicators using nullable integer types.
- Standardise scheduled and actual flight time representations.

## Missing Values

- Preserve missing cancellation reasons for non-cancelled flights.
- Preserve missing delay cause values when information is not applicable.
- Preserve missing standard arrival delays for cancelled and diverted flights.
- Preserve missing diversion attributes for non-diverted flights.
- Retain records with missing aircraft registration identifiers.
- Investigate unexpected missing values before applying corrections.
- Do not perform arbitrary mean, median or mode imputation.

## Duplicate Records

- Check exact duplicate records.
- Validate the candidate business key.
- Investigate conflicting records before removing duplicates.
- Document any removed records.

## Numerical Validation

- Preserve negative signed arrival and departure delays.
- Investigate negative distances and elapsed durations.
- Preserve extreme delays unless evidence establishes an error.
- Validate cancellation and diversion indicators.
- Validate delay indicators against the 15-minute threshold.
- Validate reported delay cause totals.

## Feature Engineering

Create attributes supporting route analysis, temporal analysis, flight outcomes, delay severity and cancellation reason reporting.

## Quality Assurance

- Record row counts before and after transformations.
- Document changes to column names and data types.
- Generate validation reports for every monthly file.
- Reconcile key performance indicators before and after cleaning.
- Prevent invalid records from being silently discarded.

## Data Quality Exceptions and Handling Policy

During multi-month validation, 179 delay cause total discrepancies were detected across 11 monthly datasets. Additionally, one delayed flight had incomplete delay cause information, and one regular arrival lacked arrival delay information.

Investigation of October 2026 identified 20 Southwest Airlines records with positive arrival delays but zero recorded minutes across all five delay cause categories. The discrepancies ranged from 82 to 332 minutes.

The following handling policy was adopted:

- Original source values are preserved.
- Delay cause discrepancies and incomplete cause information are classified as data quality warnings.
- Records with unreliable cause information are excluded from delay cause contribution analysis but retained for other applicable analyses.
- Regular flights with missing arrival delay information are classified as Unknown.
- Unknown arrival outcomes are excluded from arrival punctuality calculations but retained in scheduled flight counts.
- Critical validation failures continue to prevent monthly dataset processing.

This approach preserves usable information while maintaining transparency regarding source data limitations.

## Output

Store validated monthly datasets in Parquet format within the data/processed directory.

## Initial Reference Metrics

| Metric | January 2025 |
|---|---:|
| Scheduled flights | 539747 |
| Eligible arrival flights | 522269 |
| Cancelled flights | 16312 |
| Diverted flights | 1166 |
| Delayed flights | 98130 |
| On-time flights | 424139 |
| Arrival delay rate | 18.79% |
| On-time arrival rate | 81.21% |

These rules will be reviewed when additional monthly datasets are processed.