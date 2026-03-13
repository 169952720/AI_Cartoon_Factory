#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
缓存管理器
提供内存缓存和Redis缓存支持
"""

import os
import json
import time
import logging
import hashlib
from typing import Dict, Any, Optional, Callable, TypeVar
from functools import wraps
from datetime import datetime, timedelta
from dataclasses import dataclass

logger = logging.getLogger(__name__)

T = TypeVar('T')


@dataclass
class CacheEntry:
    """缓存条目"""
    key: str
    value: Any
    expires_at: float
    created_at: float
    access_count: int = 0


class CacheManager:
    """缓存管理器"""
    
    def __init__(self, default_ttl: int = 3600, max_size: int = 1000):
        """
        初始化缓存管理器
        
        Args:
            default_ttl: 默认过期时间（秒）
            max_size: 最大缓存条目数
        """
        self.default_ttl = default_ttl
        self.max_size = max_size
        self._cache: Dict[str, CacheEntry] = {}
        self._redis_client = None
        self._use_redis = False
        self._try_init_redis()
    
    def _try_init_redis(self):
        """尝试初始化Redis"""
        try:
            import redis
            redis_host = os.getenv('REDIS_HOST', 'localhost')
            redis_port = int(os.getenv('REDIS_PORT', 6379))
            redis_db = int(os.getenv('REDIS_DB', 0))
            
            self._redis_client = redis.Redis(
                host=redis_host,
                port=redis_port,
                db=redis_db,
                decode_responses=True
            )
            self._redis_client.ping()
            self._use_redis = True
            logger.info("Redis缓存已启用")
        except Exception:
            logger.info("Redis不可用，使用内存缓存")
    
    def _get_cache_key(self, prefix: str, *args, **kwargs) -> str:
        """生成缓存键"""
        key_parts = [prefix]
        key_parts.extend(str(arg) for arg in args)
        
        sorted_kwargs = sorted(kwargs.items())
        key_parts.extend(f"{k}={v}" for k, v in sorted_kwargs)
        
        key_string = ":".join(key_parts)
        return hashlib.md5(key_string.encode()).hexdigest()
    
    def _clean_expired(self):
        """清理过期缓存"""
        now = time.time()
        expired_keys = [
            key for key, entry in self._cache.items()
            if entry.expires_at < now
        ]
        
        for key in expired_keys:
            del self._cache[key]
        
        if len(self._cache) > self.max_size:
            sorted_entries = sorted(
                self._cache.items(),
                key=lambda x: x[1].access_count
            )
            excess = len(self._cache) - self.max_size
            for key, _ in sorted_entries[:excess]:
                del self._cache[key]
    
    def get(self, key: str) -> Optional[Any]:
        """
        获取缓存值
        
        Args:
            key: 缓存键
            
        Returns:
            缓存值或None
        """
        if self._use_redis:
            try:
                value = self._redis_client.get(key)
                if value:
                    return json.loads(value)
            except Exception as e:
                logger.error(f"Redis获取失败: {e}")
        
        if key in self._cache:
            entry = self._cache[key]
            if entry.expires_at > time.time():
                entry.access_count += 1
                return entry.value
            else:
                del self._cache[key]
        
        return None
    
    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        """
        设置缓存值
        
        Args:
            key: 缓存键
            value: 缓存值
            ttl: 过期时间（秒）
            
        Returns:
            是否成功
        """
        ttl = ttl or self.default_ttl
        expires_at = time.time() + ttl
        
        try:
            entry = CacheEntry(
                key=key,
                value=value,
                expires_at=expires_at,
                created_at=time.time()
            )
            
            self._cache[key] = entry
            self._clean_expired()
            
            if self._use_redis:
                try:
                    self._redis_client.setex(
                        key,
                        ttl,
                        json.dumps(value, ensure_ascii=False)
                    )
                except Exception as e:
                    logger.error(f"Redis设置失败: {e}")
            
            return True
        except Exception as e:
            logger.error(f"设置缓存失败: {e}")
            return False
    
    def delete(self, key: str) -> bool:
        """
        删除缓存值
        
        Args:
            key: 缓存键
            
        Returns:
            是否成功
        """
        if key in self._cache:
            del self._cache[key]
        
        if self._use_redis:
            try:
                self._redis_client.delete(key)
            except Exception as e:
                logger.error(f"Redis删除失败: {e}")
        
        return True
    
    def clear(self, pattern: Optional[str] = None) -> int:
        """
        清空缓存
        
        Args:
            pattern: 键模式（可选）
            
        Returns:
            删除的条目数
        """
        count = 0
        
        if pattern:
            keys_to_delete = [k for k in self._cache.keys() if pattern in k]
            count = len(keys_to_delete)
            for key in keys_to_delete:
                del self._cache[key]
        else:
            count = len(self._cache)
            self._cache.clear()
        
        if self._use_redis:
            try:
                if pattern:
                    keys = self._redis_client.keys(f"*{pattern}*")
                    if keys:
                        self._redis_client.delete(*keys)
                else:
                    self._redis_client.flushdb()
            except Exception as e:
                logger.error(f"Redis清空失败: {e}")
        
        return count
    
    def cached(self, prefix: str = 'cache', ttl: Optional[int] = None):
        """
        缓存装饰器
        
        Args:
            prefix: 键前缀
            ttl: 过期时间
            
        Returns:
            装饰器
        """
        def decorator(func: Callable[..., T]) -> Callable[..., T]:
            @wraps(func)
            def wrapper(*args, **kwargs) -> T:
                cache_key = self._get_cache_key(prefix, func.__name__, *args, **kwargs)
                
                cached_value = self.get(cache_key)
                if cached_value is not None:
                    return cached_value
                
                result = func(*args, **kwargs)
                self.set(cache_key, result, ttl)
                return result
            
            return wrapper
        return decorator
    
    def get_stats(self) -> Dict[str, Any]:
        """
        获取缓存统计
        
        Returns:
            统计信息
        """
        self._clean_expired()
        
        return {
            'memory_cache_size': len(self._cache),
            'memory_cache_max_size': self.max_size,
            'use_redis': self._use_redis,
            'default_ttl': self.default_ttl
        }
