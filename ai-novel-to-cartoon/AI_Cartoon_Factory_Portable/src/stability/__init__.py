
    from .health_monitor import HealthMonitor

from .error_recovery import ErrorRecoveryManager
from .auto_fixer import AutoFixer
# -*- coding: utf-8 -*-
"""
AI漫剧生成系统 - 稳定性模块
包含错误恢复、自动修复和健康监控功能
"""


__all__ = ['ErrorRecoveryManager', 'AutoFixer']

try:
    __all__.append('HealthMonitor')
except ImportError:
    HealthMonitor = None
