
"""
并行处理器
支持多线程/多进程并行处理批量任务
"""

import logging
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor, as_completed
from threading import Event
import time

from .batch_manager import BatchManager, BatchTask, BatchStatus

logger = logging.getLogger(__name__)


class ParallelProcessor:
    """并行处理器"""

    def __init__(self, batch_manager, max_workers=4, use_processes=False):
        self.batch_manager = batch_manager
        self.max_workers = max_workers
        self.use_processes = use_processes
        
        self._stop_event = Event()
        self._is_running = False

    def process_batch(self, batch_id, callback=None):
        """处理整个批量作业"""
        job = self.batch_manager.get_job(batch_id)
        if not job:
            logger.error(f"批量作业不存在: {batch_id}")
            return {'success': False, 'error': '批量作业不存在'}
        
        logger.info(f"开始处理批量作业: {batch_id}")
        self._is_running = True
        self._stop_event.clear()
        
        results = []
        errors = []
        
        try:
            ExecutorClass = ProcessPoolExecutor if self.use_processes else ThreadPoolExecutor
            
            with ExecutorClass(max_workers=self.max_workers) as executor:
                future_to_task = {}
                
                for task in job.tasks:
                    if task.status == BatchStatus.PENDING:
                        future = executor.submit(self._execute_task, task)
                        future_to_task[future] = task
                
                for future in as_completed(future_to_task):
                    if self._stop_event.is_set():
                        break
                    
                    task = future_to_task[future]
                    try:
                        result = future.result()
                        results.append(result)
                        
                        if callback:
                            callback(task, result)
                            
                    except Exception as e:
                        error_msg = f"任务执行失败: {task.task_id} - {e}"
                        logger.error(error_msg)
                        errors.append({'task_id': task.task_id, 'error': str(e)})
            
            if self._stop_event.is_set():
                logger.info(f"批量作业处理被中断: {batch_id}")
                return {'success': False, 'error': '处理被中断', 'results': results, 'errors': errors}
            
        except Exception as e:
            logger.error(f"批量作业处理失败: {batch_id} - {e}")
            return {'success': False, 'error': str(e), 'results': results, 'errors': errors}
        finally:
            self._is_running = False
        
        success_rate = len(results) / len(job.tasks) * 100 if job.tasks else 0
        
        logger.info(f"批量作业处理完成: {batch_id}, 成功率: {success_rate:.1f}%")
        
        return {
            'success': True,
            'batch_id': batch_id,
            'results': results,
            'errors': errors,
            'success_rate': success_rate
        }

    def _execute_task(self, task):
        """执行单个任务"""
        logger.info(f"开始执行任务: {task.task_id}")
        
        self.batch_manager.update_task_status(task.task_id, BatchStatus.RUNNING)
        
        try:
            handler = self.batch_manager.task_handlers.get(task.task_type)
            
            if not handler:
                raise ValueError(f"未找到任务处理器: {task.task_type}")
            
            result = handler(task.params)
            
            self.batch_manager.update_task_status(
                task.task_id, 
                BatchStatus.COMPLETED, 
                result=result
            )
            
            logger.info(f"任务执行成功: {task.task_id}")
            return {'task_id': task.task_id, 'success': True, 'result': result}
            
        except Exception as e:
            error_msg = str(e)
            self.batch_manager.update_task_status(
                task.task_id, 
                BatchStatus.FAILED, 
                error=error_msg
            )
            logger.error(f"任务执行失败: {task.task_id} - {error_msg}")
            raise

    def stop_processing(self):
        """停止处理"""
        self._stop_event.set()
        logger.info("停止并行处理")

    @property
    def is_running(self):
        """是否正在运行"""
        return self._is_running
