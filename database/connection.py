import logging
from contextlib import contextmanager
from typing import Any, Dict, List, Optional, Tuple

import sqlalchemy
from google.cloud.sql.connector import Connector
from sqlalchemy.exc import SQLAlchemyError

logger = logging.getLogger(__name__)


class CloudSQLConnector:
    """
    Database connection manager using Google Cloud SQL Connector.
    Handles connection pooling, query execution, and resource cleanup.
    """

    def __init__(self, config: Dict[str, Any]):
        """
        Initialize the database manager with configuration.
        """
        self.config = config
        self.connector = None
        self.pool = None
        self._validate_config()

    def _validate_config(self):
        """Validate required configuration parameters."""
        required_keys = [
            "INSTANCE_CONNECTION_NAME",
            "DB_USER",
            "DB_PASSWORD",
            "DB_NAME",
        ]
        missing_keys = [key for key in required_keys if not self.config.get(key)]

        if missing_keys:
            raise ValueError(
                f"Missing required configuration keys: {', '.join(missing_keys)}"
            )

    def _create_connection_factory(self):
        """Create a connection factory function for SQLAlchemy."""

        def get_conn():
            """Create a database connection using Cloud SQL Connector."""
            if not self.connector:
                raise RuntimeError("Database connector not initialized")

            return self.connector.connect(
                instance_connection_string=self.config["INSTANCE_CONNECTION_NAME"],
                driver=self.config.get("DB_DRIVER", "pg8000"),
                user=self.config["DB_USER"],
                password=self.config["DB_PASSWORD"],
                db=self.config["DB_NAME"],
            )

        return get_conn

    def initialize(self):
        """Initialize the database connection pool."""
        try:
            if self.pool is not None:
                logger.warning("Database connection pool already initialized")
                return

            # Initialize connector
            self.connector = Connector()
            logger.info("Google Cloud SQL Connector initialized")

            # Create connection pool
            self.pool = sqlalchemy.create_engine(
                url=f"postgresql+{self.config.get('DB_DRIVER', 'pg8000')}://",
                creator=self._create_connection_factory(),
                pool_size=self.config.get("DB_POOL_SIZE", 5),
                max_overflow=self.config.get("DB_MAX_OVERFLOW", 10),
                pool_timeout=self.config.get("DB_POOL_TIMEOUT", 30),
                pool_recycle=self.config.get("DB_POOL_RECYCLE", 3600),
                echo=self.config.get("DEBUG", False),
            )

            # Test connection
            self._test_connection()
            logger.info("Database connection pool initialized successfully")

        except Exception as e:
            logger.error(f"Failed to initialize database connection pool: {e}")
            self.cleanup()
            raise

    def _test_connection(self):
        """Test database connectivity."""
        with self.get_connection() as conn:
            conn.execute(sqlalchemy.text("SELECT 1"))

    @contextmanager
    def get_connection(self):
        """
        Context manager for database connections with proper error handling.
        """
        if not self.pool:
            raise RuntimeError("Database connection pool not initialized")

        conn = None
        try:
            conn = self.pool.connect()
            yield conn

        except SQLAlchemyError as e:
            if conn:
                conn.rollback()
            logger.error(f"Database error: {e}")
            raise

        except Exception as e:
            if conn:
                conn.rollback()
            logger.error(f"Unexpected error in database operation: {e}")
            raise

        finally:
            if conn:
                conn.close()

    def execute_query(
        self,
        query,
        params: Optional[Dict[str, Any]] = None,
        fetch_one: bool = False,
        fetch_all: bool = False,
    ):
        """
        Execute a database query with proper error handling.
        """
        try:
            with self.get_connection() as conn:
                if isinstance(query, str):
                    query = sqlalchemy.text(query)

                result = conn.execute(query, params or {})

                if fetch_one:
                    return result.fetchone()
                elif fetch_all:
                    return result.fetchall()
                else:
                    # For INSERT/UPDATE/DELETE, commit and return result
                    conn.commit()
                    return result

        except Exception as e:
            logger.error(f"Query execution failed: {e}")
            raise

    def execute_transaction(
        self, operations: List[Tuple[str, Optional[Dict[str, Any]]]]
    ):
        """
        Execute multiple operations in a single transaction.
        """
        try:
            with self.get_connection() as conn:
                results = []

                for query, params in operations:
                    if isinstance(query, str):
                        query = sqlalchemy.text(query)

                    result = conn.execute(query, params or {})
                    results.append(result)

                conn.commit()
                return results

        except Exception as e:
            logger.error(f"Transaction failed: {e}")
            raise

    def health_check(self) -> bool:
        """
        Perform a database health check.
        """
        try:
            with self.get_connection() as conn:
                conn.execute(sqlalchemy.text("SELECT 1"))
            return True

        except Exception as e:
            logger.error(f"Database health check failed: {e}")
            return False

    def get_pool_status(self) -> Dict[str, Any]:
        """
        Get connection pool status information.
        """
        if not self.pool:
            return {"status": "not_initialized"}

        try:
            pool_status = self.pool.pool.status()
            return {
                "status": "healthy",
                "size": pool_status.get("pool_size", "unknown"),
                "checked_in": pool_status.get("checked_in", "unknown"),
                "checked_out": pool_status.get("checked_out", "unknown"),
                "overflow": pool_status.get("overflow", "unknown"),
            }
        except Exception as e:
            logger.error(f"Failed to get pool status: {e}")
            return {"status": "error", "error": str(e)}

    def cleanup(self):
        """Clean up database connections and connector."""
        try:
            if self.pool:
                self.pool.dispose()
                self.pool = None
                logger.info("Database connection pool disposed")

            if self.connector:
                self.connector.close()
                self.connector = None
                logger.info("Database connector closed")

        except Exception as e:
            logger.error(f"Error during connection cleanup: {e}")

    def __enter__(self):
        """Context manager entry."""
        self.initialize()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit with cleanup."""
        self.cleanup()

    def __del__(self):
        """Destructor to ensure cleanup."""
        self.cleanup()
