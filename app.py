import os
from typing import Dict

from dotenv import load_dotenv
from flask import Flask, jsonify, request

from database.cloud_sql_client import CloudSQLClient
from handlers.ratings import create_rating_handler, get_ratings_handler

load_dotenv()

app = Flask(__name__)


def initialize_db(config: Dict[str, str]):
    """Initialize database connection."""
    try:
        # Validate environment variables
        required_env_vars = ["DB_USER", "DB_PASSWORD", "DB_NAME"]
        missing_vars = [var for var in required_env_vars if not os.getenv(var)]

        if missing_vars:
            raise ValueError(f"Missing required environment variables: {missing_vars}")

        client = CloudSQLClient()
        success = client.initialize(config=config)

        if not success:
            raise RuntimeError("Failed to initialize database")

        return True

    except Exception as e:
        raise


@app.route("/api/v1/ratings", methods=["GET"])
def get_ratings():
    return get_ratings_handler()


@app.route("/api/v1/rating", methods=["POST"])
def create_rating():
    data = request.get_json()
    if not data:
        return jsonify({"error": "No JSON data provided"}), 400
    return create_rating_handler(data)


if __name__ == "__main__":

    GCP_PROJECT = os.getenv("GCP_PROJECT")
    GCP_DB_INSTANCE_LOCATION = os.getenv("GCP_DB_INSTANCE_LOCATION")
    DB_INSTANCE_NAME = os.getenv("DB_INSTANCE_NAME")

    DB_CONFIG = {
        "INSTANCE_CONNECTION_NAME": f"{GCP_PROJECT}:{GCP_DB_INSTANCE_LOCATION}:{DB_INSTANCE_NAME}",
        "DB_USER": os.getenv("DB_USER"),
        "DB_PASSWORD": os.getenv("DB_PASSWORD"),
        "DB_NAME": os.getenv("DB_NAME"),
        "DB_DRIVER": os.getenv("DB_DRIVER"),
    }
    initialize_db(config=DB_CONFIG)

    port = int(os.getenv("PORT", 8080))
    app.run(host="0.0.0.0", port=port, debug=True)
