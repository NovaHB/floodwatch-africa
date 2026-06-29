"""Load the EM-DAT flood dataset into BigQuery.

Reads the EM-DAT Excel export, cleans it up, filters for African flood
events, and loads the result into:

    africa-growth-lens.floodwatch_africa.raw_emdat_floods

Run:
    python scripts/load_emdat_to_bigquery.py
"""

import re
from datetime import datetime, timezone

import pandas as pd
from google.cloud import bigquery
from google.oauth2 import service_account

# --- Configuration -----------------------------------------------------------

EXCEL_PATH = (
    r"C:\Users\NOVEMH\Downloads"
    r"\public_emdat_custom_request_2026-06-29_9353777b-7e44-4af8-a17a-66348ee8165a.xlsx"
)
SHEET_NAME = "EM-DAT Data"

SERVICE_ACCOUNT_KEY = r"C:\Users\NOVEMH\.dbt\africa-growth-lens-94c792f80cfd.json"

PROJECT_ID = "africa-growth-lens"
DATASET = "floodwatch_africa"
TABLE = "raw_emdat_floods"
TABLE_ID = f"{PROJECT_ID}.{DATASET}.{TABLE}"


def clean_column_name(name: str) -> str:
    """Lowercase, replace spaces with underscores, strip special characters."""
    name = name.strip().lower()
    # Normalise currency/units before stripping symbols so they survive cleanly,
    # e.g. "Total Damage ('000 US$)" -> "total_damage_000_usd".
    name = name.replace("'000", "000")
    name = name.replace("us$", "usd")
    name = name.replace("$", "usd")
    name = name.replace("%", "pct")
    # Replace any run of non-alphanumeric characters with a single underscore.
    name = re.sub(r"[^0-9a-z]+", "_", name)
    # Collapse repeats and trim leading/trailing underscores.
    name = re.sub(r"_+", "_", name).strip("_")
    return name


def main() -> None:
    print(f"Reading {EXCEL_PATH} (sheet: {SHEET_NAME}) ...")
    df = pd.read_excel(EXCEL_PATH, sheet_name=SHEET_NAME)
    print(f"  read {len(df):,} total rows, {len(df.columns)} columns")

    # Clean column names.
    df.columns = [clean_column_name(c) for c in df.columns]

    # Filter for Africa only.
    if "region" not in df.columns:
        raise KeyError(
            f"Expected a 'region' column after cleaning; got: {list(df.columns)}"
        )
    df = df[df["region"] == "Africa"].copy()
    print(f"  {len(df):,} rows after filtering for Region = 'Africa'")

    # Add load timestamp.
    df["loaded_at"] = datetime.now(timezone.utc)

    # Load to BigQuery.
    credentials = service_account.Credentials.from_service_account_file(
        SERVICE_ACCOUNT_KEY
    )
    client = bigquery.Client(project=PROJECT_ID, credentials=credentials)

    job_config = bigquery.LoadJobConfig(
        write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE,
        autodetect=True,
    )

    print(f"Loading {len(df):,} rows to {TABLE_ID} ...")
    job = client.load_table_from_dataframe(df, TABLE_ID, job_config=job_config)
    job.result()  # Wait for completion.

    table = client.get_table(TABLE_ID)
    print(f"Loaded {table.num_rows:,} rows into {TABLE_ID}")


if __name__ == "__main__":
    main()
