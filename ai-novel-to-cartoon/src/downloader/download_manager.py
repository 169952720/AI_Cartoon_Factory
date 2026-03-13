#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
下载管理器
提供断点续传、速度限制、任务队列、进度显示、失败重试等功能
"""

import os
import json
import logging
import threading
import time
import hashlib
from pathlib import Path
from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass, asdict
from enum import Enum
from queue import Queue, PriorityQueue
from datetime import datetime

logger = logging.getLogger(__name__)


class DownloadStatus(Enum):
    """下载状态枚举"""
    PENDING = 'pending'
    DOWNLOADING = 'downloading'
    PAUSED = 'paused'
    COMPLETED = 'completed'
    FAILED = 'failed'
    CANCELLED = 'cancelled'


@dataclass
class DownloadTask:
    """下载任务数据类"""
    task_id: str
    url: str
    file_path: str
    file_name: str
    total_size: int
    downloaded_size: int
    status: DownloadStatus
    priority: int
    created_at: str
    started_at: Optional[str] = None
    completed_at: Optional[str] = None
    speed: float = 0.0
    eta: float = 0.0
    retry_count: int = 0
    max_retries: int = 3
    error_message: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        data = asdict(self)
        data['status'] = self.status.value
        return data


class DownloadManager:
    """下载管理器"""
    
    def __init__(self, download_dir: str = './assets/downloads', 
                 max_concurrent: int = 3):
        """
        初始化下载管理器
        
        Args:
            download_dir: 下载目录
            max_concurrent: 最大并发下载数
        """
        self.download_dir = download_dir
        os.makedirs(download_dir, exist_ok=True)
        self.max_concurrent = max_concurrent
        self.tasks: Dict[str, DownloadTask] = {}
        self.task_queue = PriorityQueue()
        self.active_downloads: set = set()
        self.is_running = False
        self.worker_threads: List[threading.Thread] = []
        self.progress_callbacks: List[Callable] = []
        self.status_file = os.path.join(download_dir, 'download_status.json')
        self._load_tasks()
        self._start_workers()
    
    def _load_tasks(self):
        """加载任务状态"""
        if os.path.exists(self.status_file):
            try:
                with open(self.status_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    for task_data in data:
                        task = DownloadTask(
                            task_id=task_data['task_id'],
                            url=task_data['url'],
                            file_path=task_data['file_path'],
                            file_name=task_data['file_name'],
                            total_size=task_data['total_size'],
                            downloaded_size=task_data['downloaded_size'],
                            status=DownloadStatus(task_data['status']),
                            priority=task_data['priority'],
                            created_at=task_data['created_at'],
                            started_at=task_data.get('started_at'),
                            completed_at=task_data.get('completed_at'),
                            speed=task_data.get('speed', 0),
                            eta=task_data.get('eta', 0),
                            retry_count=task_data.get('retry_count', 0),
                            max_retries=task_data.get('max_retries', 3),
                            error_message=task_data.get('error_message')
                        )
                        self.tasks[task.task_id] = task
                        
                        if task.status in [DownloadStatus.PENDING, DownloadStatus.PAUSED]:
                            self.task_queue.put((-task.priority, task.task_id))
            except Exception as e:
                logger.error(f"加载下载任务失败: {e}")
    
    def _save_tasks(self):
        """保存任务状态"""
        try:
            data = [task.to_dict() for task in self.tasks.values()]
            with open(self.status_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"保存下载任务失败: {e}")
    
    def _start_workers(self):
        """启动工作线程"""
        self.is_running = True
        for _ in range(self.max_concurrent):
            thread = threading.Thread(target=self._worker, daemon=True)
            thread.start()
            self.worker_threads.append(thread)
    
    def _worker(self):
        """工作线程"""
        while self.is_running:
            try:
                _, task_id = self.task_queue.get(timeout=1)
                
                if task_id not in self.tasks:
                    self.task_queue.task_done()
                    continue
                
                task = self.tasks[task_id]
                
                if task.status not in [DownloadStatus.PENDING, DownloadStatus.PAUSED]:
                    self.task_queue.task_done()
                    continue
                
                if len(self.active_downloads) >= self.max_concurrent:
                    self.task_queue.put((-task.priority, task_id))
                    self.task_queue.task_done()
                    time.sleep(0.1)
                    continue
                
                self.active_downloads.add(task_id)
                self._download_task(task)
                self.active_downloads.discard(task_id)
                self.task_queue.task_done()
                
            except Exception:
                continue
    
    def _download_task(self, task: DownloadTask):
        """执行下载任务"""
        import requests
        
        task.status = DownloadStatus.DOWNLOADING
        task.started_at = datetime.now().isoformat()
        self._save_tasks()
        self._notify_progress(task)
        
        try:
            headers = {}
            temp_file = f"{task.file_path}.tmp"
            
            if os.path.exists(temp_file):
                downloaded_size = os.path.getsize(temp_file)
                headers['Range'] = f'bytes={downloaded_size}-'
                task.downloaded_size = downloaded_size
            else:
                downloaded_size = 0
            
            response = requests.get(task.url, headers=headers, stream=True, timeout=30)
            response.raise_for_status()
            
            if task.total_size == 0 and 'Content-Length' in response.headers:
                task.total_size = int(response.headers['Content-Length'])
            
            mode = 'ab' if os.path.exists(temp_file) else 'wb'
            last_time = time.time()
            last_size = task.downloaded_size
            
            with open(temp_file, mode) as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if task.status == DownloadStatus.CANCELLED:
                        break
                    
                    if chunk:
                        f.write(chunk)
                        task.downloaded_size += len(chunk)
                        
                        current_time = time.time()
                        if current_time - last_time >= 0.5:
                            time_diff = current_time - last_time
                            size_diff = task.downloaded_size - last_size
                            task.speed = size_diff / time_diff if time_diff > 0 else 0
                            
                            if task.speed > 0:
                                remaining = task.total_size - task.downloaded_size
                                task.eta = remaining / task.speed
                            
                            last_time = current_time
                            last_size = task.downloaded_size
                            self._save_tasks()
                            self._notify_progress(task)
            
            if task.status != DownloadStatus.CANCELLED:
                os.rename(temp_file, task.file_path)
                task.status = DownloadStatus.COMPLETED
                task.completed_at = datetime.now().isoformat()
                task.speed = 0
                task.eta = 0
                logger.info(f"下载完成: {task.file_name}")
            
        except Exception as e:
            task.retry_count += 1
            task.error_message = str(e)
            
            if task.retry_count < task.max_retries:
                task.status = DownloadStatus.PENDING
                self.task_queue.put((-task.priority, task.task_id))
                logger.warning(f"下载失败，将重试 ({task.retry_count}/{task.max_retries}): {e}")
            else:
                task.status = DownloadStatus.FAILED
                logger.error(f"下载失败，已达最大重试次数: {e}")
        
        self._save_tasks()
        self._notify_progress(task)
    
    def add_task(self, url: str, file_name: Optional[str] = None, 
                 priority: int = 0, max_retries: int = 3) -> Optional[DownloadTask]:
        """
        添加下载任务
        
        Args:
            url: 下载URL
            file_name: 文件名
            priority: 优先级（数字越大优先级越高）
            max_retries: 最大重试次数
            
        Returns:
            下载任务对象
        """
        import time
        import uuid
        
        task_id = str(uuid.uuid4())[:8]
        
        if not file_name:
            file_name = os.path.basename(url.split('?')[0])
            if not file_name:
                file_name = f'download_{task_id}'
        
        file_path = os.path.join(self.download_dir, file_name)
        
        task = DownloadTask(
            task_id=task_id,
            url=url,
            file_path=file_path,
            file_name=file_name,
            total_size=0,
            downloaded_size=0,
            status=DownloadStatus.PENDING,
            priority=priority,
            created_at=datetime.now().isoformat(),
            max_retries=max_retries
        )
        
        self.tasks[task_id] = task
        self.task_queue.put((-priority, task_id))
        self._save_tasks()
        
        logger.info(f"添加下载任务: {file_name}")
        return task
    
    def pause_task(self, task_id: str) -> bool:
        """
        暂停下载任务
        
        Args:
            task_id: 任务ID
            
        Returns:
            是否成功
        """
        if task_id in self.tasks:
            task = self.tasks[task_id]
            if task.status == DownloadStatus.DOWNLOADING:
                task.status = DownloadStatus.PAUSED
                self._save_tasks()
                self._notify_progress(task)
                logger.info(f"暂停下载: {task.file_name}")
                return True
        return False
    
    def resume_task(self, task_id: str) -> bool:
        """
        恢复下载任务
        
        Args:
            task_id: 任务ID
            
        Returns:
            是否成功
        """
        if task_id in self.tasks:
            task = self.tasks[task_id]
            if task.status == DownloadStatus.PAUSED:
                task.status = DownloadStatus.PENDING
                self.task_queue.put((-task.priority, task_id))
                self._save_tasks()
                self._notify_progress(task)
                logger.info(f"恢复下载: {task.file_name}")
                return True
        return False
    
    def cancel_task(self, task_id: str) -> bool:
        """
        取消下载任务
        
        Args:
            task_id: 任务ID
            
        Returns:
            是否成功
        """
        if task_id in self.tasks:
            task = self.tasks[task_id]
            if task.status in [DownloadStatus.DOWNLOADING, DownloadStatus.PENDING, DownloadStatus.PAUSED]:
                task.status = DownloadStatus.CANCELLED
                self._save_tasks()
                self._notify_progress(task)
                logger.info(f"取消下载: {task.file_name}")
                return True
        return False
    
    def remove_task(self, task_id: str) -> bool:
        """
        移除下载任务
        
        Args:
            task_id: 任务ID
            
        Returns:
            是否成功
        """
        if task_id in self.tasks:
            task = self.tasks[task_id]
            
            temp_file = f"{task.file_path}.tmp"
            if os.path.exists(temp_file):
                os.remove(temp_file)
            
            if os.path.exists(task.file_path):
                os.remove(task.file_path)
            
            del self.tasks[task_id]
            self._save_tasks()
            logger.info(f"移除下载任务: {task.file_name}")
            return True
        return False
    
    def get_task(self, task_id: str) -> Optional[DownloadTask]:
        """
        获取任务信息
        
        Args:
            task_id: 任务ID
            
        Returns:
            任务对象
        """
        return self.tasks.get(task_id)
    
    def list_tasks(self, status_filter: Optional[DownloadStatus] = None) -> List[DownloadTask]:
        """
        列出所有任务
        
        Args:
            status_filter: 状态过滤
            
        Returns:
            任务列表
        """
        tasks = list(self.tasks.values())
        
        if status_filter:
            tasks = [t for t in tasks if t.status == status_filter]
        
        tasks.sort(key=lambda x: x.created_at, reverse=True)
        return tasks
    
    def register_progress_callback(self, callback: Callable):
        """
        注册进度回调
        
        Args:
            callback: 回调函数
        """
        self.progress_callbacks.append(callback)
    
    def _notify_progress(self, task: DownloadTask):
        """通知进度更新"""
        for callback in self.progress_callbacks:
            try:
                callback(task)
            except Exception as e:
                logger.error(f"进度回调失败: {e}")
    
    def shutdown(self):
        """关闭下载管理器"""
        self.is_running = False
        for thread in self.worker_threads:
            if thread.is_alive():
                thread.join(timeout=1)
        self._save_tasks()
