# AeroInsight — Data Source Documentation

## Dataset Name

Reporting Carrier On-Time Performance (1987–present)

## Data Provider

United States Department of Transportation — Bureau of Transportation Statistics (BTS)

## Source URL

https://www.transtats.bts.gov/DL_SelectFields.aspx?QO_fu146_anzr=b0-gvzr&gnoyr_VQ=FGJ

## Official Data Dictionary

https://transtats.bts.gov/Fields.asp?gnoyr_VQ=FGJ

## Proposed Analysis Period

January 2025 to December 2025.

Initial data profiling will be conducted using January 2025.

## Geographic Coverage

Reported non-stop domestic flight operations within the United States.

## Data Format

Monthly CSV files.

## Granularity

One record represents an individual reported flight operation.

## Dataset Selection Rationale

- Authoritative and identifiable original data source.
- Recent historical flight records.
- Availability of airline, airport, route and temporal attributes.
- Availability of delay, cancellation and diversion information.
- Support for descriptive and diagnostic analytics.
- Suitability for SQL, Python, Excel, Power BI and AI-assisted reporting.

## Limitations

- The dataset does not represent global airline operations.
- Passenger-level booking information and financial information are not included in the selected table.
- Some attributes are applicable only to particular flight outcomes.
- Historical associations do not establish causation.
- Reporting coverage and data quality require validation.

## Data Handling Policy

Original CSV files will remain unchanged in the data/raw directory.

All transformations will be performed through reproducible scripts or notebooks.

Raw datasets will not be committed to GitHub.

## Data Validation Status

Pending inspection of downloaded records, field definitions, data types, missing values, duplicate records and business-rule consistency.