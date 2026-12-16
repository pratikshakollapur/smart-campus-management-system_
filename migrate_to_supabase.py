
import sqlite3
import psycopg2
import tomllib
from pathlib import Path
from datetime import datetime
from psycopg2.extras import execute_batch

# Read Supabase connection string
secrets_path = Path(__file__).parent / ".streamlit" / "secrets.toml"

with open(secrets_path, "rb") as f:
    secrets = tomllib.load(f)

DATABASE_URL = secrets["DATABASE_URL"]

tables = [
    "students",
    "attendance",
    "academic_records",
    "users",
    "complaints",
    "service_requests"
]

id_columns = {
    "students": "student_id",
    "attendance": "attendance_id",
    "academic_records": "academic_id",
    "users": "user_id",
    "complaints": "complaint_id",
    "service_requests": "request_id"
}


def migrate():

    local = sqlite3.connect("campus.db")
    local.row_factory = sqlite3.Row

    cloud = psycopg2.connect(DATABASE_URL)

    try:
        with cloud:
            with cloud.cursor() as cursor:

                # Check that all Supabase tables are empty
                print("Checking Supabase tables...")

                for table in tables:
                    cursor.execute(
                        f"SELECT COUNT(*) FROM public.{table}"
                    )

                    if cursor.fetchone()[0] > 0:
                        raise Exception(
                            f"Table '{table}' is not empty. "
                            "Migration stopped."
                        )

                print("All tables are empty. Starting migration...\n")

                # Transfer records in batches
                for table in tables:

                    rows = local.execute(
                        f"SELECT * FROM {table}"
                    ).fetchall()

                    if not rows:
                        print(f"{table}: 0 records")
                        continue

                    columns = rows[0].keys()

                    column_sql = ", ".join(
                        f'"{column}"' for column in columns
                    )

                    placeholders = ", ".join(
                        ["%s"] * len(columns)
                    )

                    query = (
                        f"INSERT INTO public.{table} "
                        f"({column_sql}) VALUES ({placeholders})"
                    )

                    values = []

                    for row in rows:
                        record = list(row)

                        if table in ["complaints", "service_requests"]:
                            index = list(columns).index("created_at")

                            if record[index]:
                                record[index] = datetime.fromisoformat(
                                    record[index]
                                )

                        values.append(tuple(record))

                    # Insert 100 records per batch
                    for start in range(0, len(values), 100):

                        batch = values[start:start + 100]

                        execute_batch(
                            cursor,
                            query,
                            batch,
                            page_size=100
                        )

                        print(
                            f"{table}: {min(start + 100, len(values))}"
                            f"/{len(values)} records inserted"
                        )

                    print(f"{table}: {len(values)} records transferred\n")

                # Reset identity sequences
                for table, id_column in id_columns.items():

                    cursor.execute(f"""
                        SELECT setval(
                            pg_get_serial_sequence(
                                'public.{table}', '{id_column}'
                            ),
                            COALESCE(MAX({id_column}), 1),
                            MAX({id_column}) IS NOT NULL
                        )
                        FROM public.{table}
                    """)

        print("\nMigration completed successfully!")

    except Exception as e:
        print("\nMigration failed:", e)
        raise

    finally:
        local.close()
        cloud.close()


if __name__ == "__main__":
    migrate()
