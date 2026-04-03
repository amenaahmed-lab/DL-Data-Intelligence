"""
Connect to BigQuery (niete-bq-prod / tbproddb) and run a simple test query.
Uses service account from config/google/service-account.json or GOOGLE_APPLICATION_CREDENTIALS.
"""
import os

# Point to your service account JSON (BigQuery access)
_here = os.path.dirname(os.path.abspath(__file__))
_root = os.path.join(_here, "..")
CREDENTIALS_PATH = os.environ.get("GOOGLE_APPLICATION_CREDENTIALS")
if not CREDENTIALS_PATH or not os.path.isfile(CREDENTIALS_PATH):
    # Prefer niete-bq-prod*.json in project root (e.g. uploaded credentials)
    import glob
    _bq_keys = glob.glob(os.path.join(_root, "niete-bq-prod*.json"))
    CREDENTIALS_PATH = _bq_keys[0] if _bq_keys else os.path.join(_root, "config", "google", "service-account.json")

PROJECT_ID = "niete-bq-prod"
DATASET_ID = "tbproddb"


def run():
    if not os.path.isfile(CREDENTIALS_PATH):
        print("Credentials not found at:", CREDENTIALS_PATH)
        print("Either:")
        print("  1. Put your BigQuery service account JSON at config/google/service-account.json")
        print("  2. Or set env: GOOGLE_APPLICATION_CREDENTIALS=C:\\path\\to\\your-key.json")
        return

    try:
        from google.cloud import bigquery
        from google.oauth2 import service_account
    except ImportError:
        print("Install the BigQuery client: pip install -r requirements-bigquery.txt")
        return

    credentials = service_account.Credentials.from_service_account_file(CREDENTIALS_PATH)
    client = bigquery.Client(project=PROJECT_ID, credentials=credentials)
    # Simple test: list tables in the dataset
    dataset_ref = f"{PROJECT_ID}.{DATASET_ID}"
    try:
        tables = list(client.list_tables(dataset_ref))
    except Exception as e:
        if "403" in str(e) or "Access Denied" in str(e) or "Permission" in str(e):
            print("Connection to BigQuery worked, but this service account does not have access to the dataset.")
            print("You need a service account key that has BigQuery Data Viewer (or similar) on project niete-bq-prod, dataset tbproddb.")
            print("See docs/BIGQUERY_CONNECTION.md for where to get the key.")
        else:
            raise
        return
    print(f"Connected to BigQuery: {PROJECT_ID}.{DATASET_ID}")
    print(f"Tables in dataset ({len(tables)}):")
    for t in tables[:20]:
        print(f"  - {t.table_id}")
    if len(tables) > 20:
        print(f"  ... and {len(tables) - 20} more")

    # Optional: run a safe count query on a known table (if it exists)
    for name in ("analytics_events", "users_teacherprofile", "Complete_Training_Table"):
        try:
            job = client.query(f"SELECT COUNT(*) AS n FROM `{dataset_ref}.{name}`")
            row = next(job.result())
            print(f"\n{name}: {row.n:,} rows")
            break
        except Exception as e:
            continue
    print("\nBigQuery connection OK.")


if __name__ == "__main__":
    run()
