from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
REPORTS_DIR = PROJECT_ROOT / "reports"
LOGS_DIR = PROJECT_ROOT / "logs"

START_YEAR = 2025
START_MONTH = 1

END_YEAR = 2026
END_MONTH = 10

DELAY_THRESHOLD = 15

PARQUET_COMPRESSION = "snappy"

DOWNLOAD_TIMEOUT = 120
MAX_RETRIES = 3

for directory in [
    RAW_DIR,
    PROCESSED_DIR,
    REPORTS_DIR,
    LOGS_DIR
]:
    directory.mkdir(
        parents=True,
        exist_ok=True
    )

REQUIRED_COLUMNS = [
    "Year",
    "Quarter",
    "Month",
    "DayofMonth",
    "DayOfWeek",
    "FlightDate",

    "Reporting_Airline",
    "DOT_ID_Reporting_Airline",
    "IATA_CODE_Reporting_Airline",
    "Tail_Number",
    "Flight_Number_Reporting_Airline",

    "OriginAirportID",
    "Origin",
    "OriginCityName",
    "OriginState",
    "OriginStateName",

    "DestAirportID",
    "Dest",
    "DestCityName",
    "DestState",
    "DestStateName",

    "CRSDepTime",
    "DepTime",
    "DepDelay",
    "DepDelayMinutes",
    "DepDel15",
    "DepTimeBlk",
    "TaxiOut",

    "CRSArrTime",
    "ArrTime",
    "ArrDelay",
    "ArrDelayMinutes",
    "ArrDel15",
    "ArrTimeBlk",
    "TaxiIn",

    "Cancelled",
    "CancellationCode",
    "Diverted",
    "DivReachedDest",
    "DivArrDelay",

    "CRSElapsedTime",
    "ActualElapsedTime",
    "AirTime",
    "Distance",

    "CarrierDelay",
    "WeatherDelay",
    "NASDelay",
    "SecurityDelay",
    "LateAircraftDelay"
]

def generate_months():
    year = START_YEAR
    month = START_MONTH

    while (year, month) <= (END_YEAR, END_MONTH):

        yield year, month

        month += 1

        if month == 13:
            month = 1
            year += 1

if __name__ == "__main__":

    months = list(generate_months())

    print("Project root:", PROJECT_ROOT)
    print("Required columns:", len(REQUIRED_COLUMNS))
    print("Total months:", len(months))
    print("First month:", months[0])
    print("Last month:", months[-1])

BTS_BASE_URL = (
    "https://transtats.bts.gov/PREZIP/"
    "On_Time_Reporting_Carrier_On_Time_"
    "Performance_1987_present"
)

DOWNLOAD_CHUNK_SIZE = 1024 * 1024

VALIDATION_CHUNK_SIZE = 100_000

DOWNLOAD_MANIFEST = (
    REPORTS_DIR / "download_manifest.csv"
)

DOWNLOAD_LOG = LOGS_DIR / "download.log"