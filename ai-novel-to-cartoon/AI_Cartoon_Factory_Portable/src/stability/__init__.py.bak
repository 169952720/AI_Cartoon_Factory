#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI漫剧生成系统 - 稳定性模块
包含错误恢复、自动修复和健康监控功能
"""

from .error_recovery import ErrorRecoveryManager
from .auto_fixer import AutoFixer

__all__ = ['ErrorRecoveryManager', 'AutoFixer']

try:
    from .health_monitor import HealthMonitor
    __all__.append('HealthMonitor')
except ImportError:
    HealthMonitor = None
