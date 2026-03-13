
"""
批量任务管理器
支持批量漫剧生成、任务队列管理、进度追踪
"""

import os
import json
import logging
from dataclasses import dataclass, field
from enum import Enum
from typing import List, Dict, Any, Optional, Callable
from datetime import datetime
from pathlib import Path
from threading import Lock
import uuid

logger = logging.getLogger(__name__)


class BatchStatus(Enum):
    """批量任务状态"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    PAUSED = "paused"
    CANCELLED = "cancelled"


@dataclass
class BatchTask:
    """批量任务"""
    task_id: str
    batch_id: str
    task_type: str
    params: Dict[str, Any]
    status: BatchStatus = BatchStatus.PENDING
    priority: int = 0
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    started_at: Optional[str] = None
    completed_at: Optional[str] = None
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    retry_count: int = 0
    max_retries: int = 3

    def to_dict(self):
        """转换为字典"""
        return {
            'task_id': self.task_id,
            'batch_id': self.batch_id,
            'task_type': self.task_type,
            'params': self.params,
            'status': self.status.value,
            'priority': self.priority,
            'created_at': self.created_at,
            'started_at': self.started_at,
            'completed_at': self.completed_at,
            'result': self.result,
            'error': self.error,
            'retry_count': self.retry_count,
            'max_retries': self.max_retries
        }

    @classmethod
    def from_dict(cls, data):
        """从字典创建"""
        return cls(
            task_id=data['task_id'],
            batch_id=data['batch_id'],
            task_type=data['task_type'],
            params=data['params'],
            status=BatchStatus(data.get('status', 'pending')),
            priority=data.get('priority', 0),
            created_at=data['created_at'],
            started_at=data.get('started_at'),
            completed_at=data.get('completed_at'),
            result=data.get('result'),
            error=data.get('error'),
            retry_count=data.get('retry_count', 0),
            max_retries=data.get('max_retries', 3)
        )


@dataclass
class BatchJob:
    """批量作业"""
    batch_id: str
    name: str
    description: str
    tasks: List[BatchTask] = field(default_factory=list)
    status: BatchStatus = BatchStatus.PENDING
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    started_at: Optional[str] = None
    completed_at: Optional[str] = None
    priority: int = 0

    @property
    def progress(self):
        """计算进度"""
        if not self.tasks:
            return 0.0
        completed = sum(1 for t in self.tasks if t.status == BatchStatus.COMPLETED)
        return completed / len(self.tasks) * 100

    def to_dict(self):
        """转换为字典"""
        return {
            'batch_id': self.batch_id,
            'name': self.name,
            'description': self.description,
            'tasks': [t.to_dict() for t in self.tasks],
            'status': self.status.value,
            'created_at': self.created_at,
            'started_at': self.started_at,
            'completed_at': self.completed_at,
            'priority': self.priority,
            'progress': self.progress
        }


class BatchManager:
    """批量任务管理器"""

    def __init__(self, data_dir='./assets/batch'):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        self.jobs_file = self.data_dir / 'batch_jobs.json'
        self._lock = Lock()
        
        self.jobs = {}
        self.task_handlers = {}
        
        self._load_jobs()

    def _load_jobs(self):
        """加载作业数据"""
        if self.jobs_file.exists():
            try:
                with open(self.jobs_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    for job_data in data:
                        job = BatchJob(
                            batch_id=job_data['batch_id'],
                            name=job_data['name'],
                            description=job_data['description'],
                            status=BatchStatus(job_data['status']),
                            created_at=job_data['created_at'],
                            started_at=job_data.get('started_at'),
                            completed_at=job_data.get('completed_at'),
                            priority=job_data.get('priority', 0)
                        )
                        job.tasks = [BatchTask.from_dict(t) for t in job_data['tasks']]
                        self.jobs[job.batch_id] = job
                logger.info(f"加载了 {len(self.jobs)} 个批量作业")
            except Exception as e:
                logger.error(f"加载批量作业失败: {e}")

    def _save_jobs(self):
        """保存作业数据"""
        try:
            data = [job.to_dict() for job in self.jobs.values()]
            with open(self.jobs_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"保存批量作业失败: {e}")

    def register_task_handler(self, task_type, handler):
        """注册任务处理器"""
        self.task_handlers[task_type] = handler
        logger.info(f"注册任务处理器: {task_type}")

    def create_batch_job(self, name, description="", priority=0):
        """创建批量作业"""
        batch_id = f"batch_{uuid.uuid4().hex[:8]}"
        job = BatchJob(
            batch_id=batch_id,
            name=name,
            description=description,
            priority=priority
        )
        
        with self._lock:
            self.jobs[batch_id] = job
            self._save_jobs()
        
        logger.info(f"创建批量作业: {batch_id} - {name}")
        return job

    def add_task(self, batch_id, task_type, params, priority=0, max_retries=3):
        """添加任务到批量作业"""
        if batch_id not in self.jobs:
            logger.error(f"批量作业不存在: {batch_id}")
            return None
        
        task_id = f"task_{uuid.uuid4().hex[:8]}"
        task = BatchTask(
            task_id=task_id,
            batch_id=batch_id,
            task_type=task_type,
            params=params,
            priority=priority,
            max_retries=max_retries
        )
        
        with self._lock:
            self.jobs[batch_id].tasks.append(task)
            self._save_jobs()
        
        logger.info(f"添加任务: {task_id} 到批量作业 {batch_id}")
        return task

    def get_job(self, batch_id):
        """获取批量作业"""
        return self.jobs.get(batch_id)

    def list_jobs(self, status=None):
        """列出批量作业"""
        jobs = list(self.jobs.values())
        if status:
            jobs = [j for j in jobs if j.status == status]
        jobs.sort(key=lambda x: x.created_at, reverse=True)
        return jobs

    def update_task_status(self, task_id, status, result=None, error=None):
        """更新任务状态"""
        for job in self.jobs.values():
            for task in job.tasks:
                if task.task_id == task_id:
                    task.status = status
                    if status == BatchStatus.RUNNING:
                        task.started_at = datetime.now().isoformat()
                    elif status in [BatchStatus.COMPLETED, BatchStatus.FAILED]:
                        task.completed_at = datetime.now().isoformat()
                    if result:
                        task.result = result
                    if error:
                        task.error = error
                    
                    self._update_job_status(job.batch_id)
                    self._save_jobs()
                    return

    def _update_job_status(self, batch_id):
        """更新作业状态"""
        job = self.jobs.get(batch_id)
        if not job:
            return
        
        tasks = job.tasks
        if not tasks:
            job.status = BatchStatus.COMPLETED
            return
        
        statuses = [t.status for t in tasks]
        
        if all(s == BatchStatus.COMPLETED for s in statuses):
            job.status = BatchStatus.COMPLETED
            job.completed_at = datetime.now().isoformat()
        elif any(s == BatchStatus.RUNNING for s in statuses):
            if job.status != BatchStatus.RUNNING:
                job.status = BatchStatus.RUNNING
                job.started_at = datetime.now().isoformat()
        elif any(s == BatchStatus.FAILED for s in statuses):
            job.status = BatchStatus.FAILED

    def get_statistics(self):
        """获取统计信息"""
        total_jobs = len(self.jobs)
        total_tasks = sum(len(job.tasks) for job in self.jobs.values())
        
        status_counts = {}
        for status in BatchStatus:
            count = sum(1 for job in self.jobs.values() for t in job.tasks if t.status == status)
            status_counts[status.value] = count
        
        return {
            'total_jobs': total_jobs,
            'total_tasks': total_tasks,
            'status_counts': status_counts
        }
