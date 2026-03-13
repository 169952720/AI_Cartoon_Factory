#!/usr/bin/env python3
"""
测试配置模块
"""

from config import config

print("测试配置模块")
print("=" * 60)

# 打印配置摘要
config.print_summary()

# 测试配置字典
print("\n配置字典:")
config_dict = config.to_dict()
for key, value in config_dict.items():
    print(f"  {key}: {value}")

print("\n配置模块测试完成！")
