#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
懒加载器
提供延迟加载和并行处理功能
"""

import os
import json
import logging
import threading
import queue
from typing import Dict, Any, List, Optional, Callable, TypeVar, Generic
from dataclasses import dataclass, field
from concurrent.futures import ThreadPoolExecutor, as_completed
from functools import wraps

logger = logging.getLogger(__name__)

T = TypeVar('T')


@dataclass
class LazyItem(Generic[T]):
    """懒加载项"""
    key: str
    loader: Callable[[], T]
    value: Optional[T] = None
    is_loaded: bool = False
    is_loading: bool = False
    error: Optional[Exception] = None
    lock: threading.Lock = field(default_factory=threading.Lock)


class LazyLoader(Generic[T]):
    """懒加载器"""
    
    def __init__(self, max_workers: int = 4):
        """
        初始化懒加载器
        
        Args:
            max_workers: 最大工作线程数
        """
        self._items: Dict[str, LazyItem[T]] = {}
        self._executor = ThreadPoolExecutor(max_workers=max_workers)
        self._preload_queue: queue.Queue = queue.Queue()
        self._preload_thread: Optional[threading.Thread] = None
        self._is_preloading = False
    
    def register(self, key: str, loader: Callable[[], T]) -> None:
        """
        注册懒加载项
        
        Args:
            key: 键
            loader: 加载函数
        """
        self._items[key] = LazyItem(
            key=key,
            loader=loader
        )
    
    def get(self, key: str, force_reload: bool = False) -> Optional[T]:
        """
        获取值
        
        Args:
            key: 键
            force_reload: 强制重新加载
            
        Returns:
            值
        """
        if key not in self._items:
            logger.warning(f"未找到懒加载项: {key}")
            return None
        
        item = self._items[key]
        
        if force_reload:
            item.is_loaded = False
            item.value = None
            item.error = None
        
        if item.is_loaded:
            return item.value
        
        if item.error:
            logger.error(f"加载失败: {key}, 错误: {item.error}")
            return None
        
        with item.lock:
            if item.is_loading:
                while item.is_loading:
                    import time
                    time.sleep(0.01)
                return item.value
            
            item.is_loading = True
            
            try:
                item.value = item.loader()
                item.is_loaded = True
                logger.info(f"懒加载完成: {key}")
            except Exception as e:
                item.error = e
                logger.error(f"懒加载失败: {key}, 错误: {e}")
            finally:
                item.is_loading = False
        
        return item.value
    
    def preload(self, keys: Optional[List[str]] = None) -> None:
        """
        预加载指定项
        
        Args:
            keys: 键列表，None表示预加载所有
        """
        target_keys = keys or list(self._items.keys())
        
        for key in target_keys:
            if key in self._items:
                self._preload_queue.put(key)
        
        if not self._is_preloading:
            self._start_preload_worker()
    
    def _start_preload_worker(self) -> None:
        """启动预加载工作线程"""
        self._is_preloading = True
        
        def worker():
            while self._is_preloading:
                try:
                    key = self._preload_queue.get(timeout=0.1)
                    self.get(key)
                    self._preload_queue.task_done()
                except queue.Empty:
                    continue
                except Exception as e:
                    logger.error(f"预加载工作线程错误: {e}")
        
        self._preload_thread = threading.Thread(target=worker, daemon=True)
        self._preload_thread.start()
    
    def stop_preload(self) -> None:
        """停止预加载"""
        self._is_preloading = False
        if self._preload_thread:
            self._preload_thread.join(timeout=1)
    
    def parallel_execute(self, tasks: List[Callable[[], T]], 
                        max_workers: Optional[int] = None) -> List[T]:
        """
        并行执行任务
        
        Args:
            tasks: 任务列表
            max_workers: 最大工作线程数
            
        Returns:
            结果列表
        """
        results: List[Optional[T]] = [None] * len(tasks)
        
        def execute_task(index: int, task: Callable[[], T]) -> None:
            try:
                results[index] = task()
            except Exception as e:
                logger.error(f"并行任务失败: {e}")
                results[index] = None
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = [
                executor.submit(execute_task, i, task)
                for i, task in enumerate(tasks)
            ]
            
            for future in as_completed(futures):
                future.result()
        
        return results
    
    def is_loaded(self, key: str) -> bool:
        """
        检查是否已加载
        
        Args:
            key: 键
            
        Returns:
            是否已加载
        """
        if key not in self._items:
            return False
        return self._items[key].is_loaded
    
    def unload(self, key: str) -> None:
        """
        卸载值
        
        Args:
            key: 键
        """
        if key in self._items:
            item = self._items[key]
            item.value = None
            item.is_loaded = False
            item.error = None
            logger.info(f"卸载: {key}")
    
    def clear(self) -> None:
        """清空所有加载项"""
        for key in self._items:
            self.unload(key)
    
    def get_stats(self) -> Dict[str, Any]:
        """
        获取统计信息
        
        Returns:
            统计信息
        """
        loaded_count = sum(1 for item in self._items.values() if item.is_loaded)
        error_count = sum(1 for item in self._items.values() if item.error)
        
        return {
            'total_items': len(self._items),
            'loaded_count': loaded_count,
            'error_count': error_count,
            'pending_count': len(self._items) - loaded_count - error_count
        }
    
    def shutdown(self) -> None:
        """关闭"""
        self.stop_preload()
        self._executor.shutdown(wait=False)
        logger.info("懒加载器已关闭")
