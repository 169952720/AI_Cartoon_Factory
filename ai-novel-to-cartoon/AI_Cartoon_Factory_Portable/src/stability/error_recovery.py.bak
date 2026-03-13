#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
错误恢复管理器
提供重试机制、状态保存和恢复功能
"""

import os
import sys
import time
import json
import logging
import traceback
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional, Callable
from functools import wraps

logger = logging.getLogger(__name__)


class ErrorRecoveryManager:
    """错误恢复管理器"""
    
    def __init__(self, recovery_dir: str = './recovery'):
        """
        初始化错误恢复管理器
        
        Args:
            recovery_dir: 恢复数据保存目录
        """
        self.recovery_dir = recovery_dir
        os.makedirs(recovery_dir, exist_ok=True)
        self.recovery_log = os.path.join(recovery_dir, 'recovery.log')
        self._setup_logging()
    
    def _setup_logging(self):
        """设置日志"""
        file_handler = logging.FileHandler(self.recovery_log, encoding='utf-8')
        file_handler.setLevel(logging.INFO)
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    def retry(
        self,
        max_attempts: int = 3,
        delay: float = 1.0,
        backoff: float = 2.0,
        exceptions: tuple = (Exception,)
    ):
        """
        重试装饰器
        
        Args:
            max_attempts: 最大尝试次数
            delay: 初始延迟时间（秒）
            backoff: 延迟增长因子
            exceptions: 需要重试的异常类型
        """
        def decorator(func: Callable):
            @wraps(func)
            def wrapper(*args, **kwargs):
                attempt = 1
                current_delay = delay
                
                while attempt <= max_attempts:
                    try:
                        return func(*args, **kwargs)
                    except exceptions as e:
                        error_msg = f"尝试 {attempt}/{max_attempts} 失败: {str(e)}"
                        logger.warning(error_msg)
                        
                        if attempt == max_attempts:
                            logger.error(f"所有尝试失败，放弃重试")
                            raise
                        
                        time.sleep(current_delay)
                        current_delay *= backoff
                        attempt += 1
                
                return None
            return wrapper
        return decorator
    
    def save_state(self, state_id: str, state_data: Dict[str, Any]) -> bool:
        """
        保存状态
        
        Args:
            state_id: 状态ID
            state_data: 状态数据
            
        Returns:
            是否保存成功
        """
        try:
            state_file = os.path.join(self.recovery_dir, f'state_{state_id}.json')
            with open(state_file, 'w', encoding='utf-8') as f:
                json.dump({
                    'state_id': state_id,
                    'timestamp': datetime.now().isoformat(),
                    'data': state_data
                }, f, ensure_ascii=False, indent=2)
            
            logger.info(f"状态保存成功: {state_id}")
            return True
        except Exception as e:
            logger.error(f"状态保存失败: {e}")
            return False
    
    def load_state(self, state_id: str) -> Optional[Dict[str, Any]]:
        """
        加载状态
        
        Args:
            state_id: 状态ID
            
        Returns:
            状态数据，加载失败返回None
        """
        try:
            state_file = os.path.join(self.recovery_dir, f'state_{state_id}.json')
            if not os.path.exists(state_file):
                logger.warning(f"状态文件不存在: {state_id}")
                return None
            
            with open(state_file, 'r', encoding='utf-8') as f:
                state_info = json.load(f)
            
            logger.info(f"状态加载成功: {state_id}")
            return state_info['data']
        except Exception as e:
            logger.error(f"状态加载失败: {e}")
            return None
    
    def delete_state(self, state_id: str) -> bool:
        """
        删除状态
        
        Args:
            state_id: 状态ID
            
        Returns:
            是否删除成功
        """
        try:
            state_file = os.path.join(self.recovery_dir, f'state_{state_id}.json')
            if os.path.exists(state_file):
                os.remove(state_file)
                logger.info(f"状态删除成功: {state_id}")
            return True
        except Exception as e:
            logger.error(f"状态删除失败: {e}")
            return False
    
    def list_states(self) -> list:
        """
        列出所有保存的状态
        
        Returns:
            状态列表
        """
        states = []
        try:
            for filename in os.listdir(self.recovery_dir):
                if filename.startswith('state_') and filename.endswith('.json'):
                    state_file = os.path.join(self.recovery_dir, filename)
                    try:
                        with open(state_file, 'r', encoding='utf-8') as f:
                            state_info = json.load(f)
                            states.append({
                                'state_id': state_info['state_id'],
                                'timestamp': state_info['timestamp']
                            })
                    except Exception:
                        pass
            
            states.sort(key=lambda x: x['timestamp'], reverse=True)
        except Exception as e:
            logger.error(f"列出状态失败: {e}")
        
        return states
    
    def safe_execute(
        self,
        func: Callable,
        fallback_value: Any = None,
        state_id: Optional[str] = None,
        *args,
        **kwargs
    ) -> Any:
        """
        安全执行函数，异常时返回备用值
        
        Args:
            func: 要执行的函数
            fallback_value: 备用值
            state_id: 状态ID（用于保存执行前状态）
            *args: 函数参数
            **kwargs: 函数关键字参数
            
        Returns:
            函数执行结果或备用值
        """
        try:
            if state_id:
                self.save_state(state_id, {
                    'func': func.__name__,
                    'args': str(args),
                    'kwargs': str(kwargs)
                })
            
            return func(*args, **kwargs)
        except Exception as e:
            error_msg = f"安全执行失败: {str(e)}\n{traceback.format_exc()}"
            logger.error(error_msg)
            return fallback_value
