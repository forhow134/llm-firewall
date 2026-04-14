"""
Cache decorators for functions
"""
import hashlib
import json
from functools import wraps
from typing import Any, Callable, Optional

from backend.cache.memory_cache import get_cache


def cache_key(*args, **kwargs) -> str:
    """
    Generate cache key from function arguments
    
    Args:
        *args: Positional arguments
        **kwargs: Keyword arguments
        
    Returns:
        Cache key string
    """
    # Convert to JSON-serializable format
    key_data = {
        "args": args,
        "kwargs": kwargs,
    }
    
    # Create hash
    key_str = json.dumps(key_data, sort_keys=True, default=str)
    return hashlib.sha256(key_str.encode()).hexdigest()


def cached(
    ttl: Optional[int] = None,
    key_prefix: Optional[str] = None,
):
    """
    Decorator to cache function results
    
    Args:
        ttl: Time-to-live in seconds
        key_prefix: Prefix for cache keys
        
    Usage:
        @cached(ttl=300, key_prefix="analyze")
        async def analyze_prompt(prompt: str):
            ...
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def async_wrapper(*args, **kwargs) -> Any:
            # Generate cache key
            prefix = key_prefix or func.__name__
            key = f"{prefix}:{cache_key(*args, **kwargs)}"
            
            # Try to get from cache
            cache = get_cache()
            cached_value = cache.get(key)
            
            if cached_value is not None:
                return cached_value
            
            # Execute function
            result = await func(*args, **kwargs)
            
            # Cache result
            cache.set(key, result, ttl=ttl)
            
            return result
        
        @wraps(func)
        def sync_wrapper(*args, **kwargs) -> Any:
            # Generate cache key
            prefix = key_prefix or func.__name__
            key = f"{prefix}:{cache_key(*args, **kwargs)}"
            
            # Try to get from cache
            cache = get_cache()
            cached_value = cache.get(key)
            
            if cached_value is not None:
                return cached_value
            
            # Execute function
            result = func(*args, **kwargs)
            
            # Cache result
            cache.set(key, result, ttl=ttl)
            
            return result
        
        # Return appropriate wrapper
        import asyncio
        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        else:
            return sync_wrapper
    
    return decorator


def cache_invalidate(key_prefix: str, *args, **kwargs):
    """
    Invalidate cache entries with given prefix
    
    Args:
        key_prefix: Cache key prefix
        *args: Arguments to include in key
        **kwargs: Keyword arguments to include in key
    """
    cache = get_cache()
    key = f"{key_prefix}:{cache_key(*args, **kwargs)}"
    cache.delete(key)


def cache_clear_all():
    """Clear all cache entries"""
    cache = get_cache()
    cache.clear()
