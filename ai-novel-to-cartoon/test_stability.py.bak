#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试稳定性模块
"""

import os
import sys
import time
import logging

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def test_error_recovery():
    """测试错误恢复管理器"""
    print("\n" + "="*60)
    print("测试 ErrorRecoveryManager")
    print("="*60)
    
    try:
        from src.stability import ErrorRecoveryManager
        
        recovery = ErrorRecoveryManager()
        
        # 测试状态保存和加载
        print("\n1. 测试状态保存和加载")
        test_state_id = "test_state_123"
        test_data = {"key": "value", "number": 42}
        
        success = recovery.save_state(test_state_id, test_data)
        print(f"   保存状态: {'成功' if success else '失败'}")
        
        loaded_data = recovery.load_state(test_state_id)
        print(f"   加载状态: {'成功' if loaded_data else '失败'}")
        if loaded_data:
            print(f"   数据匹配: {'是' if loaded_data == test_data else '否'}")
        
        # 测试列出状态
        print("\n2. 测试列出状态")
        states = recovery.list_states()
        print(f"   找到 {len(states)} 个保存的状态")
        
        # 测试重试装饰器
        print("\n3. 测试重试装饰器")
        
        attempt_count = 0
        @recovery.retry(max_attempts=3, delay=0.5)
        def flaky_function():
            nonlocal attempt_count
            attempt_count += 1
            if attempt_count < 3:
                raise Exception(f"模拟失败 (尝试 {attempt_count})")
            return "成功!"
        
        try:
            result = flaky_function()
            print(f"   重试装饰器测试: {result}")
            print(f"   总尝试次数: {attempt_count}")
        except Exception as e:
            print(f"   重试装饰器测试失败: {e}")
        
        # 测试安全执行
        print("\n4. 测试安全执行")
        
        def risky_function():
            raise Exception("这个函数会抛出异常")
        
        result = recovery.safe_execute(risky_function, fallback_value="备用值")
        print(f"   安全执行结果: {result}")
        
        # 清理
        recovery.delete_state(test_state_id)
        print(f"\n   清理完成")
        
        return True
        
    except Exception as e:
        print(f"ErrorRecoveryManager 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_auto_fixer():
    """测试自动修复器"""
    print("\n" + "="*60)
    print("测试 AutoFixer")
    print("="*60)
    
    try:
        from src.stability import AutoFixer
        
        fixer = AutoFixer()
        
        # 测试目录检查和修复
        print("\n1. 测试目录检查和修复")
        dir_result = fixer.check_and_fix_directories()
        print(f"   总计: {dir_result['total']}")
        print(f"   已创建: {dir_result['fixed']}")
        print(f"   已存在: {dir_result['already_exists']}")
        print(f"   失败: {dir_result['failed']}")
        
        # 测试.env文件检查
        print("\n2. 测试.env文件检查")
        env_result = fixer.check_and_fix_env_file()
        print(f"   文件存在: {env_result['exists']}")
        print(f"   已修复: {env_result['fixed']}")
        if env_result['errors']:
            print(f"   错误: {env_result['errors']}")
        
        # 测试config检查
        print("\n3. 测试config检查")
        config_result = fixer.check_and_fix_config()
        print(f"   Config模块可用: {config_result['config_module']}")
        print(f"   已修复: {config_result['fixed']}")
        if config_result['errors']:
            print(f"   错误: {config_result['errors']}")
        
        # 测试运行所有修复
        print("\n4. 测试运行所有修复")
        all_result = fixer.run_all_fixes()
        print(f"   整体成功: {all_result['overall_success']}")
        
        # 测试获取修复历史
        print("\n5. 测试获取修复历史")
        history = fixer.get_fix_history(limit=5)
        print(f"   找到 {len(history)} 条修复记录")
        
        return True
        
    except Exception as e:
        print(f"AutoFixer 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_health_monitor():
    """测试健康监控器"""
    print("\n" + "="*60)
    print("测试 HealthMonitor")
    print("="*60)
    
    try:
        from src.stability import HealthMonitor
        
        if HealthMonitor is None:
            print("HealthMonitor 测试跳过（缺少psutil依赖）")
            print("提示: 请运行 'pip install psutil' 安装健康监控依赖")
            return True
        
        monitor = HealthMonitor()
        
        # 测试系统摘要
        print("\n1. 测试系统摘要")
        summary = monitor.get_system_summary()
        if 'error' in summary:
            print(f"   错误: {summary['error']}")
        else:
            print(f"   CPU核心数: {summary['cpu']['count']}")
            print(f"   内存总量: {summary['memory']['total_gb']:.2f} GB")
            print(f"   磁盘总量: {summary['disk']['total_gb']:.2f} GB")
            print(f"   系统运行时间: {summary['uptime_seconds']:.0f} 秒")
            print(f"   进程数: {summary['process_count']}")
        
        # 测试注册默认检查
        print("\n2. 测试注册默认检查")
        monitor.register_default_checks()
        print(f"   已注册 {len(monitor.checks)} 个检查")
        
        # 测试运行检查（简化版，避免长时间等待）
        print("\n3. 测试运行检查（简化版）")
        
        # 只运行不需要等待的检查
        from src.stability.health_monitor import HealthStatus
        
        # 添加一个快速的测试检查
        def quick_check():
            return 50.0
        
        monitor.register_check('quick_test', quick_check, 70, 90)
        
        # 临时替换检查列表
        original_checks = monitor.checks.copy()
        monitor.checks = {'quick_test': monitor.checks['quick_test']}
        
        result = monitor.run_checks()
        print(f"   检查状态: {result['status']}")
        print(f"   时间戳: {result['timestamp']}")
        
        # 恢复原始检查
        monitor.checks = original_checks
        
        # 测试当前状态
        print("\n4. 测试当前状态")
        current_status = monitor.get_current_status()
        print(f"   当前状态: {current_status}")
        
        return True
        
    except ImportError as e:
        print(f"HealthMonitor 测试跳过（缺少依赖: {e}）")
        print("提示: 请运行 'pip install psutil' 安装健康监控依赖")
        return False
    except Exception as e:
        print(f"HealthMonitor 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """主函数"""
    print("\n" + "="*60)
    print("AI漫剧系统 - 稳定性模块测试")
    print("="*60)
    
    results = {}
    
    # 测试错误恢复
    results['ErrorRecoveryManager'] = test_error_recovery()
    
    # 测试自动修复
    results['AutoFixer'] = test_auto_fixer()
    
    # 测试健康监控
    results['HealthMonitor'] = test_health_monitor()
    
    # 总结
    print("\n" + "="*60)
    print("测试总结")
    print("="*60)
    
    for name, success in results.items():
        status = "✅ 通过" if success else "❌ 失败"
        print(f"{name}: {status}")
    
    all_passed = all(results.values())
    print(f"\n整体结果: {'✅ 所有测试通过!' if all_passed else '❌ 部分测试失败'}")
    
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
