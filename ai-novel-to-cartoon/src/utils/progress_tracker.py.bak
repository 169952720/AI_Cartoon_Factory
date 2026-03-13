"""
进度跟踪工具
"""

import time
from typing import Dict, List, Optional
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class ProgressTracker:
    """进度跟踪器"""
    
    def __init__(self, total_steps: int = 10):
        self.total_steps = total_steps
        self.current_step = 0
        self.start_time = None
        self.end_time = None
        self.steps = []
        self.errors = []
    
    def start(self) -> None:
        """开始跟踪"""
        self.start_time = time.time()
        self.current_step = 0
        self.steps = []
        self.errors = []
        logger.info("进度跟踪开始")
    
    def update(self, step_name: str, progress_percent: int,
               details: Optional[Dict] = None) -> None:
        """
        更新进度
        
        Args:
            step_name: 步骤名称
            progress_percent: 进度百分比
            details: 详细信息
        """
        self.current_step += 1
        current_time = time.time()
        elapsed = current_time - self.start_time if self.start_time else 0
        
        step_info = {
            "step": self.current_step,
            "name": step_name,
            "progress": progress_percent,
            "timestamp": datetime.now().isoformat(),
            "elapsed_seconds": elapsed,
            "details": details or {}
        }
        
        self.steps.append(step_info)
        
        # 计算预估剩余时间
        if progress_percent > 0:
            total_estimated = elapsed / (progress_percent / 100)
            remaining = total_estimated - elapsed
        else:
            remaining = 0
        
        logger.info(f"进度: {progress_percent}% - {step_name} "
                   f"(耗时: {elapsed:.1f}s, 剩余: {remaining:.1f}s)")
    
    def add_error(self, error_message: str, step: Optional[str] = None) -> None:
        """
        添加错误
        
        Args:
            error_message: 错误信息
            step: 步骤名称
        """
        error_info = {
            "message": error_message,
            "step": step or f"步骤{self.current_step}",
            "timestamp": datetime.now().isoformat()
        }
        
        self.errors.append(error_info)
        logger.error(f"错误[{error_info['step']}]: {error_message}")
    
    def complete(self, final_message: str = "完成") -> None:
        """完成跟踪"""
        self.end_time = time.time()
        total_time = self.end_time - self.start_time if self.start_time else 0
        
        completion_info = {
            "message": final_message,
            "total_steps": self.current_step,
            "total_time_seconds": total_time,
            "completion_time": datetime.now().isoformat(),
            "errors_count": len(self.errors)
        }
        
        self.steps.append(completion_info)
        logger.info(f"进度跟踪完成 - 总耗时: {total_time:.2f}s, 步骤: {self.current_step}, 错误: {len(self.errors)}")
    
    def fail(self, error_message: str) -> None:
        """标记为失败"""
        self.add_error(error_message, "最终失败")
        self.complete(f"失败: {error_message}")
    
    def get_progress(self) -> Dict:
        """获取当前进度"""
        if not self.steps:
            return {"progress": 0, "current_step": 0, "elapsed": 0}
        
        latest_step = self.steps[-1]
        elapsed = time.time() - self.start_time if self.start_time else 0
        
        return {
            "progress": latest_step.get("progress", 0),
            "current_step": self.current_step,
            "current_step_name": latest_step.get("name", ""),
            "elapsed_seconds": elapsed,
            "total_steps": self.total_steps,
            "errors": len(self.errors)
        }
    
    def get_summary(self) -> Dict:
        """获取进度摘要"""
        total_time = 0
        if self.start_time:
            if self.end_time:
                total_time = self.end_time - self.start_time
            else:
                total_time = time.time() - self.start_time
        
        return {
            "start_time": datetime.fromtimestamp(self.start_time).isoformat() if self.start_time else None,
            "end_time": datetime.fromtimestamp(self.end_time).isoformat() if self.end_time else None,
            "total_time_seconds": total_time,
            "total_steps_completed": self.current_step,
            "total_steps_planned": self.total_steps,
            "errors": self.errors,
            "steps": self.steps
        }
    
    def get_elapsed_time(self) -> float:
        """获取已用时间"""
        if not self.start_time:
            return 0
        if self.end_time:
            return self.end_time - self.start_time
        return time.time() - self.start_time
    
    def print_summary(self) -> None:
        """打印进度摘要"""
        summary = self.get_summary()
        
        print("\n" + "=" * 60)
        print("进度摘要")
        print("=" * 60)
        
        print(f"总耗时: {summary['total_time_seconds']:.2f}秒")
        print(f"完成步骤: {summary['total_steps_completed']}/{summary['total_steps_planned']}")
        print(f"错误数量: {len(summary['errors'])}")
        
        if summary['errors']:
            print("\n错误列表:")
            for error in summary['errors']:
                print(f"  - [{error['step']}] {error['message']}")
        
        print("\n步骤详情:")
        for step in summary['steps']:
            if 'progress' in step:
                print(f"  [{step['progress']:3}%] {step.get('name', '未知步骤')} "
                      f"(耗时: {step.get('elapsed_seconds', 0):.1f}s)")
        
        print("=" * 60)

# 全局进度跟踪器实例
global_tracker = ProgressTracker()
