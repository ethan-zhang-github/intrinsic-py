"""
Local caching mechanism using SQLite.
"""

import sqlite3
import pickle
import hashlib
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional, Any
import pandas as pd


class DataCache:
    """SQLite-based cache for financial data."""
    
    DEFAULT_CACHE_DIR = Path.home() / ".intrinsic_py" / "cache"
    DEFAULT_EXPIRE_DAYS = 7
    
    def __init__(
        self, 
        cache_dir: Optional[Path] = None,
        expire_days: int = DEFAULT_EXPIRE_DAYS
    ):
        self.cache_dir = cache_dir or self.DEFAULT_CACHE_DIR
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.db_path = self.cache_dir / "cache.db"
        self.expire_days = expire_days
        self._init_db()
    
    def _init_db(self) -> None:
        """Initialize the SQLite database."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS cache (
                    key TEXT PRIMARY KEY,
                    value BLOB,
                    created_at TIMESTAMP,
                    expire_at TIMESTAMP
                )
            """)
            conn.commit()
    
    def _generate_key(self, func_name: str, *args, **kwargs) -> str:
        """Generate a unique cache key."""
        key_data = f"{func_name}:{args}:{sorted(kwargs.items())}"
        return hashlib.md5(key_data.encode()).hexdigest()
    
    def get(self, key: str) -> Optional[Any]:
        """Get cached value if exists and not expired."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                "SELECT value, expire_at FROM cache WHERE key = ?",
                (key,)
            )
            row = cursor.fetchone()
            
            if row is None:
                return None
            
            value_blob, expire_at_str = row
            expire_at = datetime.fromisoformat(expire_at_str)
            
            if datetime.now() > expire_at:
                self.delete(key)
                return None
            
            return pickle.loads(value_blob)
    
    def set(
        self, 
        key: str, 
        value: Any, 
        expire_days: Optional[int] = None
    ) -> None:
        """Set a cached value."""
        expire_days = expire_days or self.expire_days
        created_at = datetime.now()
        expire_at = created_at + timedelta(days=expire_days)
        value_blob = pickle.dumps(value)
        
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO cache (key, value, created_at, expire_at)
                VALUES (?, ?, ?, ?)
                """,
                (key, value_blob, created_at.isoformat(), expire_at.isoformat())
            )
            conn.commit()
    
    def delete(self, key: str) -> None:
        """Delete a cached value."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("DELETE FROM cache WHERE key = ?", (key,))
            conn.commit()
    
    def clear(self) -> None:
        """Clear all cached values."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("DELETE FROM cache")
            conn.commit()
    
    def clear_expired(self) -> int:
        """Clear expired cache entries. Returns number of deleted entries."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                "DELETE FROM cache WHERE expire_at < ?",
                (datetime.now().isoformat(),)
            )
            conn.commit()
            return cursor.rowcount


def cached(func_or_expire_days=None, expire_days: int = DataCache.DEFAULT_EXPIRE_DAYS):
    """
    Decorator for caching function results.
    
    Usage:
        @cached
        def my_function(): ...
        
        @cached(expire_days=30)
        def my_function(): ...
    """
    cache = DataCache()
    
    def decorator(func):
        def wrapper(*args, **kwargs):
            # Skip caching if explicitly disabled
            use_cache = kwargs.pop("use_cache", True)
            
            if not use_cache:
                return func(*args, **kwargs)
            
            key = cache._generate_key(func.__name__, *args, **kwargs)
            cached_value = cache.get(key)
            
            if cached_value is not None:
                return cached_value
            
            result = func(*args, **kwargs)
            cache.set(key, result, expire_days)
            return result
        
        return wrapper
    
    # Handle both @cached and @cached(expire_days=N)
    if callable(func_or_expire_days):
        return decorator(func_or_expire_days)
    else:
        if func_or_expire_days is not None:
            expire_days = func_or_expire_days
        return decorator
