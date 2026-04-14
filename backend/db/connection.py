"""
Database connection and initialization
"""
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Optional

from backend.config import get_settings


class DatabaseConnection:
    """
    SQLite database connection manager with connection pooling
    """
    
    def __init__(self, database_url: str):
        """
        Initialize database connection
        
        Args:
            database_url: SQLite database URL (e.g., sqlite:///./data.db)
        """
        # Parse database URL
        if database_url.startswith("sqlite:///"):
            self.db_path = database_url[10:]
        else:
            self.db_path = database_url
        
        # Ensure parent directory exists
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        
        # Connection pool (simple threading local storage)
        self._local = None
    
    def _get_connection(self) -> sqlite3.Connection:
        """Get thread-local connection"""
        import threading
        
        if not hasattr(threading.current_thread(), '_db_connection'):
            conn = sqlite3.connect(
                self.db_path,
                check_same_thread=False,
            )
            # Enable WAL mode for better concurrency
            conn.execute("PRAGMA journal_mode=WAL")
            # Enable foreign keys
            conn.execute("PRAGMA foreign_keys=ON")
            # Return rows as dictionaries
            conn.row_factory = sqlite3.Row
            
            threading.current_thread()._db_connection = conn
        
        return threading.current_thread()._db_connection
    
    @contextmanager
    def get_db(self):
        """
        Get database connection context manager
        
        Yields:
            sqlite3.Connection
        """
        conn = self._get_connection()
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
    
    def execute(self, query: str, params: tuple = ()):
        """
        Execute a query
        
        Args:
            query: SQL query
            params: Query parameters
            
        Returns:
            Cursor
        """
        with self.get_db() as conn:
            cursor = conn.execute(query, params)
            return cursor
    
    def executemany(self, query: str, params_list: list):
        """
        Execute many queries
        
        Args:
            query: SQL query
            params_list: List of parameter tuples
        """
        with self.get_db() as conn:
            conn.executemany(query, params_list)
    
    def fetchone(self, query: str, params: tuple = ()) -> Optional[dict]:
        """
        Execute query and fetch one result
        
        Args:
            query: SQL query
            params: Query parameters
            
        Returns:
            Dictionary or None
        """
        cursor = self.execute(query, params)
        row = cursor.fetchone()
        return dict(row) if row else None
    
    def fetchall(self, query: str, params: tuple = ()) -> list:
        """
        Execute query and fetch all results
        
        Args:
            query: SQL query
            params: Query parameters
            
        Returns:
            List of dictionaries
        """
        cursor = self.execute(query, params)
        return [dict(row) for row in cursor.fetchall()]
    
    def close(self):
        """Close all connections"""
        import threading
        
        if hasattr(threading.current_thread(), '_db_connection'):
            threading.current_thread()._db_connection.close()
            delattr(threading.current_thread(), '_db_connection')


# Global database instance
_db_instance: Optional[DatabaseConnection] = None


def get_db() -> DatabaseConnection:
    """Get or create global database instance"""
    global _db_instance
    
    if _db_instance is None:
        settings = get_settings()
        _db_instance = DatabaseConnection(settings.database_url)
    
    return _db_instance
