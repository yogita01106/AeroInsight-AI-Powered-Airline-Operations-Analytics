import requests
import zipfile

from io import BytesIO

from config import (
    RAW_DIR,
    BTS_BASE_URL,
    generate_months
)

def download_month(year, month):

    file_path = RAW_DIR / f"flights_{year}_{month:02d}.csv"

    if file_path.exists():
        print(f"Already exists: {file_path.name}")
        return

    url = f"{BTS_BASE_URL}_{year}_{month}.zip"

    print(f"Downloading {year}-{month:02d}")

    response = requests.get(url, timeout=120)
    response.raise_for_status()

    with zipfile.ZipFile(BytesIO(response.content)) as archive:

        csv_files = [
            name for name in archive.namelist()
            if name.lower().endswith(".csv")
        ]

        if len(csv_files) != 1:
            raise ValueError("Expected exactly one CSV")

        data = archive.read(csv_files[0])

        temp_path = file_path.with_suffix(".csv.part")
        temp_path.write_bytes(data)
        temp_path.replace(file_path)

    print(f"Saved: {file_path.name}")

if __name__ == "__main__":
    for year, month in generate_months():

        download_month(year, month)
