#!/usr/bin/env python3
"""
测试API客户端
"""

import logging
from src.base_client import volc_client
from config import config

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

print("测试API客户端")
print("=" * 60)

# 测试客户端配置
print("\n客户端配置:")
print(f"  基础URL: {volc_client.base_url}")
print(f"  API密钥: {volc_client.api_key[:4]}...{volc_client.api_key[-4:]}")
print(f"  超时时间: {volc_client.timeout}秒")

# 测试文生图功能
print("\n测试文生图功能:")
try:
    prompt = "一个穿着蓝色衣服的男孩在森林中奔跑"
    success, result = volc_client.text_to_image(prompt)
    print(f"  文生图请求: {'成功' if success else '失败'}")
    if result:
        print(f"  响应: {result}")
except Exception as e:
    logger.error(f"文生图测试失败: {e}")

# 测试图生视频功能（模拟）
print("\n测试图生视频功能:")
try:
    # 这里只是模拟测试，实际需要真实的图片文件
    image_path = "test_image.jpg"
    success, result = volc_client.image_to_video(image_path)
    print(f"  图生视频请求: {'成功' if success else '失败'}")
    if result:
        print(f"  响应: {result}")
except Exception as e:
    logger.error(f"图生视频测试失败: {e}")

print("\nAPI客户端测试完成！")
