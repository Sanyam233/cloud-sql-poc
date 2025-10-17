from pathlib import Path

import sqlalchemy

from database.cloud_sql_client import CloudSQLClient


def get_ratings_from_pg():
    """Find ratings from database - all SQL logic here."""
    try:
        client_instance = CloudSQLClient()
        if not client_instance.is_initialized:
            raise RuntimeError("Database client not initialized")
        client = client_instance.get_client()
        with client.get_connection() as conn:
            query = sqlalchemy.text("SELECT * FROM ratings")
            result = conn.execute(query)
            rows = [dict(r) for r in result.mappings().all()]
            return rows
    except RuntimeError as e:
        raise
    except Exception as e:
        raise RuntimeError(f"Database operation failed: {e}")


def create_rating_in_pg(params):
    """Create a new rating in the database."""
    client_instance = CloudSQLClient()

    if not client_instance.is_initialized:
        raise RuntimeError("Database client not initialized")

    client = client_instance.get_client()

    sql_file = Path(__file__).parent.parent / "sql" / "create_rating.sql"
    with open(sql_file, "r") as f:
        query_text = f.read()

    with client.get_connection() as conn:
        query = sqlalchemy.text(query_text)
        result = conn.execute(
            query,
            {
                "name": params.get("name"),
                "origin": params.get("origin"),
                "rating": params.get("rating"),
            },
        )

        conn.commit()

        # Get the inserted row
        row = result.fetchone()
        if row:
            return dict(row._mapping)
        else:
            raise RuntimeError("Failed to create rating")
