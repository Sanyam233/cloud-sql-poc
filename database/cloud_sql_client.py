from typing import Any, Dict

from .connection import CloudSQLConnector


class CloudSQLClient:
    """Singleton wrapper for CloudSQLClient."""

    _instance = None
    _client = None
    _initialized = False

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def initialize(self, config: Dict[str, Any]) -> bool:
        """Initialize the database client with config."""
        if self._initialized:
            return True

        try:
            if self._client is None:
                # Validate required config keys
                required_keys = [
                    "INSTANCE_CONNECTION_NAME",
                    "DB_USER",
                    "DB_PASSWORD",
                    "DB_NAME",
                ]
                missing_keys = [key for key in required_keys if not config.get(key)]

                if missing_keys:
                    raise ValueError(f"Missing required config keys: {missing_keys}")

                self._client = CloudSQLConnector(config)
                self._client.initialize()
                self._initialized = True
                return True

        except Exception as e:
            self._client = None
            self._initialized = False
            raise

    def get_client(self) -> CloudSQLConnector:
        """Get the database client instance."""
        if not self._initialized or self._client is None:
            raise RuntimeError("Database not initialized. Call initialize() first.")
        return self._client

    @property
    def is_initialized(self) -> bool:
        """Check if the client is initialized."""
        return self._initialized and self._client is not None

    def cleanup(self):
        """Clean up the database client."""
        if self._client:
            try:
                self._client.cleanup()
            finally:
                self._client = None
                self._initialized = False
