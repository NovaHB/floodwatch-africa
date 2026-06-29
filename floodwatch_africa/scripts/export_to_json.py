"""Export the FloodWatch Africa mart tables from BigQuery to JSON.

Queries each mart table in:

    africa-growth-lens.floodwatch_africa

and writes the rows to data/<name>.json (one JSON array per file) for use
by downstream dashboards / front-ends.

Run:
    python scripts/export_to_json.py
"""

from pathlib import Path

from google.cloud import bigquery
from google.oauth2 import service_account

# --- Configuration -----------------------------------------------------------

SERVICE_ACCOUNT_KEY = r"C:\Users\NOVEMH\.dbt\africa-growth-lens-94c792f80cfd.json"

PROJECT_ID = "africa-growth-lens"
DATASET = "floodwatch_africa"

# Output directory, resolved relative to the project root (the parent of the
# scripts/ folder) so the script works regardless of the current directory.
DATA_DIR = Path(__file__).resolve().parent.parent / "data"

# Mapping of mart table name -> output JSON filename.
EXPORTS = {
    "mart_floods_by_country": "floods_by_country.json",
    "mart_floods_by_year": "floods_by_year.json",
    "mart_severity_trends": "severity_trends.json",
    "mart_nigeria_floods": "nigeria_floods.json",
}


def main() -> None:
    credentials = service_account.Credentials.from_service_account_file(
        SERVICE_ACCOUNT_KEY
    )
    client = bigquery.Client(project=PROJECT_ID, credentials=credentials)

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    for table, filename in EXPORTS.items():
        table_id = f"{PROJECT_ID}.{DATASET}.{table}"
        print(f"Querying {table_id} ...")

        df = client.query(f"select * from `{table_id}`").to_dataframe()

        out_path = DATA_DIR / filename
        # date_format='iso' renders dates/timestamps as ISO-8601 strings;
        # orient='records' produces a top-level array of row objects.
        df.to_json(out_path, orient="records", date_format="iso", indent=2)

        print(f"  exported {len(df):,} rows -> {out_path}")


if __name__ == "__main__":
    main()
