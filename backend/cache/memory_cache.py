"""
Memory cache implementation with TTL support
"""
import time
import threading
from collections import OrderedDict
from typing import Any, Dict, Optional, Tuple


class MemoryCache:
    """
    Thread-safe memory cache with TTL and LRU eviction
    """
    
    def __init__(self, max_size: int = 1000, default_ttl: int = 3600):
        """
        Initialize memory cache
        
        Args:
            max_size: Maximum number of items to store
            default_ttl: Default time-to-live in seconds
        """
        self.max_size = max_size
        self.default_ttl = default_ttl
        
        # OrderedDict for LRU eviction
        self._cache: OrderedDict[str, Tuple[Any, float, float]] = OrderedDict()
        
        # Thread lock for safety
        self._lock = threading.RLock()
        
        # Stats
        self._hits = 0
        self._misses = 0
    
    def get(self, key: str) -> Optional[Any]:
        """
        Get value from cache
        
        Args:
            key: Cache key
            
        Returns:
            Cached value or None if not found/expired
        """
        with self._lock:
            if key not in self._cache:
                self._misses += 1
                return None
            
            value, expiry, created_at = self._cache[key]
            
            # Check if expired
            if time.time() > expiry:
                del self._cache[key]
                self._misses += 1
                return None
            
            # Move to end for LRU
            self._cache.move_to_end(key)
            self._hits += 1
            
            return value
    
    def set(
        self,
        key: str,
        value: Any,
        ttl: Optional[int] = None,
    ) -> None:
        """
        Set value in cache
        
        Args:
            key: Cache key
            value: Value to cache
            ttl: Time-to-live in seconds (uses default if None)
        """
        with self._lock:
            # Calculate expiry
            ttl_value = ttl if ttl is not None else self.default_ttl
            expiry = time.time() + ttl_value
            created_at = time.time()
            
            # Remove if exists (to update position)
            if key in self._cache:
                del self._cache[key]
            
            # Add to cache
            self._cache[key] = (value, expiry, created_at)
            
            # Evict if over size limit
            while len(self._cache) > self.max_size:
                self._cache.popitem(last=False)
    
    def delete(self, key: str) -> bool:
        """
        Delete value from cache
        
        Args:
            key: Cache key
            
        Returns:
            True if deleted, False if not found
        """
        with self._lock:
            if key in self._cache:
                del self._cache[key]
                return True
            return False
    
    def clear(self) -> None:
        """Clear all cached values"""
        with self._lock:
            self._cache.clear()
            self._hits = 0
            self._misses = 0
    
    def cleanup_expired(self) -> int:
        """
        Remove all expired items
        
        Returns:
            Number of items removed
        """
        with self._lock:
            current_time = time.time()
            expired_keys = [
                key for key, (_, expiry, _) in self._cache.items()
                if current_time > expiry
            ]
            
            for key in expired_keys:
                del self._cache[key]
            
            return len(expired_keys)
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Get cache statistics
        
        Returns:
            Dictionary with stats
        """
        with self._lock:
            total_requests = self._hits + self._misses
            hit_rate = self._hits / total_requests if total_requests > 0 else 0.0
            
            return {
                "size": len(self._cache),
                "max_size": self.max_size,
                "hits": self._hits,
                "misses": self._misses,
                "hit_rate": hit_rate,
                "total_requests": total_requests,
            }
    
    def get_size(self) -> int:
        """Get current cache size"""
        with self._lock:
            return len(self._cache)
    
    def exists(self, key: str) -> bool:
        """
        Check if key exists and is not expired
        
        Args:
            key: Cache key
            
        Returns:
            True if exists and not expired
        """
        return self.get(key) is not None


# Global cache instance
_cache_instance: Optional[MemoryCache] = None


def get_cache() -> MemoryCache:
    """Get or create global cache instance"""
    global _cache_instance
    
    if _cache_instance is None:
        from backend.config import get_settings
        settings = get_settings()
        
        _cache_instance = MemoryCache(
            max_size=getattr(settings, 'cache_max_size', 1000),
            default_ttl=settings.cache_ttl,
        )
    
    return _cache_instance
