#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
健康监控系统
提供系统健康状态监控和告警功能
"""

import os
import sys
import time
import json
import logging
import psutil
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Callable

logger = logging.getLogger(__name__)


class HealthStatus:
    """健康状态枚举"""
    HEALTHY = 'healthy'
    WARNING = 'warning'
    CRITICAL = 'critical'
    UNKNOWN = 'unknown'


class HealthMonitor:
    """健康监控器"""
    
    def __init__(self, log_dir: str = './logs'):
        """
        初始化健康监控器
        
        Args:
            log_dir: 日志目录
        """
        self.log_dir = log_dir
        os.makedirs(log_dir, exist_ok=True)
        self.health_log_file = os.path.join(log_dir, 'health.log')
        self.current_status = HealthStatus.UNKNOWN
        self.checks = {}
        self.alert_callbacks = []
        self._setup_logging()
    
    def _setup_logging(self):
        """设置日志"""
        file_handler = logging.FileHandler(self.health_log_file, encoding='utf-8')
        file_handler.setLevel(logging.INFO)
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    def register_check(self, check_name: str, check_func: Callable, 
                      warning_threshold: Optional[float] = None,
                      critical_threshold: Optional[float] = None):
        """
        注册健康检查
        
        Args:
            check_name: 检查名称
            check_func: 检查函数，返回数值结果
            warning_threshold: 警告阈值
            critical_threshold: 严重阈值
        """
        self.checks[check_name] = {
            'func': check_func,
            'warning_threshold': warning_threshold,
            'critical_threshold': critical_threshold
        }
        logger.info(f"注册健康检查: {check_name}")
    
    def check_cpu_usage(self) -> float:
        """检查CPU使用率"""
        return psutil.cpu_percent(interval=1)
    
    def check_memory_usage(self) -> float:
        """检查内存使用率"""
        return psutil.virtual_memory().percent
    
    def check_disk_usage(self, path: str = '.') -> float:
        """检查磁盘使用率"""
        return psutil.disk_usage(path).percent
    
    def check_disk_space(self, path: str = '.') -> float:
        """检查可用磁盘空间（GB）"""
        return psutil.disk_usage(path).free / (1024 ** 3)
    
    def check_process_count(self) -> int:
        """检查进程数"""
        return len(psutil.pids())
    
    def check_uptime(self) -> float:
        """检查系统运行时间（秒）"""
        return time.time() - psutil.boot_time()
    
    def register_default_checks(self):
        """注册默认健康检查"""
        self.register_check('cpu_usage', self.check_cpu_usage, 70, 90)
        self.register_check('memory_usage', self.check_memory_usage, 80, 95)
        self.register_check('disk_usage', self.check_disk_usage, 80, 95)
        self.register_check('disk_space', self.check_disk_space, 10, 5)
    
    def run_checks(self) -> Dict[str, Any]:
        """
        运行所有健康检查
        
        Returns:
            检查结果
        """
        results = {
            'timestamp': datetime.now().isoformat(),
            'status': HealthStatus.HEALTHY,
            'checks': {}
        }
        
        for check_name, check_config in self.checks.items():
            try:
                value = check_config['func']()
                check_result = {
                    'value': value,
                    'status': HealthStatus.HEALTHY
                }
                
                if check_config['critical_threshold'] is not None:
                    if check_name in ['disk_space']:
                        if value < check_config['critical_threshold']:
                            check_result['status'] = HealthStatus.CRITICAL
                    else:
                        if value > check_config['critical_threshold']:
                            check_result['status'] = HealthStatus.CRITICAL
                
                if check_result['status'] == HealthStatus.HEALTHY and check_config['warning_threshold'] is not None:
                    if check_name in ['disk_space']:
                        if value < check_config['warning_threshold']:
                            check_result['status'] = HealthStatus.WARNING
                    else:
                        if value > check_config['warning_threshold']:
                            check_result['status'] = HealthStatus.WARNING
                
                if check_result['status'] == HealthStatus.CRITICAL:
                    results['status'] = HealthStatus.CRITICAL
                elif check_result['status'] == HealthStatus.WARNING and results['status'] != HealthStatus.CRITICAL:
                    results['status'] = HealthStatus.WARNING
                
                results['checks'][check_name] = check_result
                
            except Exception as e:
                logger.error(f"健康检查失败 {check_name}: {e}")
                results['checks'][check_name] = {
                    'value': None,
                    'status': HealthStatus.UNKNOWN,
                    'error': str(e)
                }
                if results['status'] == HealthStatus.HEALTHY:
                    results['status'] = HealthStatus.WARNING
        
        self.current_status = results['status']
        self._log_health_result(results)
        
        if results['status'] != HealthStatus.HEALTHY:
            self._trigger_alerts(results)
        
        return results
    
    def _log_health_result(self, result: Dict[str, Any]):
        """记录健康检查结果"""
        try:
            log_entry = json.dumps(result, ensure_ascii=False)
            logger.info(f"健康检查: {log_entry}")
        except Exception as e:
            logger.error(f"记录健康检查结果失败: {e}")
    
    def register_alert_callback(self, callback: Callable):
        """
        注册告警回调
        
        Args:
            callback: 回调函数，接收健康检查结果
        """
        self.alert_callbacks.append(callback)
        logger.info("注册告警回调")
    
    def _trigger_alerts(self, result: Dict[str, Any]):
        """
        触发告警
        
        Args:
            result: 健康检查结果
        """
        for callback in self.alert_callbacks:
            try:
                callback(result)
            except Exception as e:
                logger.error(f"告警回调失败: {e}")
    
    def get_current_status(self) -> str:
        """
        获取当前健康状态
        
        Returns:
            健康状态
        """
        return self.current_status
    
    def get_system_summary(self) -> Dict[str, Any]:
        """
        获取系统摘要信息
        
        Returns:
            系统摘要
        """
        try:
            cpu_count = psutil.cpu_count()
            cpu_freq = psutil.cpu_freq()
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('.')
            
            return {
                'cpu': {
                    'count': cpu_count,
                    'frequency_mhz': cpu_freq.current if cpu_freq else None,
                    'usage_percent': psutil.cpu_percent()
                },
                'memory': {
                    'total_gb': memory.total / (1024 ** 3),
                    'available_gb': memory.available / (1024 ** 3),
                    'used_percent': memory.percent
                },
                'disk': {
                    'total_gb': disk.total / (1024 ** 3),
                    'free_gb': disk.free / (1024 ** 3),
                    'used_percent': disk.percent
                },
                'uptime_seconds': time.time() - psutil.boot_time(),
                'process_count': len(psutil.pids())
            }
        except Exception as e:
            logger.error(f"获取系统摘要失败: {e}")
            return {'error': str(e)}
