
"""
批处理系统模块
支持批量漫剧生成、任务队列、并行处理
"""

from .batch_manager import BatchManager, BatchTask, BatchStatus
from .parallel_processor import ParallelProcessor

__all__ = [
    'BatchManager',
    'BatchTask',
    'BatchStatus',
    'ParallelProcessor'
]
