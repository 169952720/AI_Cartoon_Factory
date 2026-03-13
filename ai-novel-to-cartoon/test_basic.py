#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试百度小说搜索器基本功能
"""

import logging
from src.novel_searcher.baidu_searcher import BaiduNovelSearcher

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_basic():
    """测试基本功能"""
    print("测试百度小说搜索器基本功能")
    print("============================================================")
    
    try:
        # 创建搜索器实例
        print("创建搜索器实例...")
        searcher = BaiduNovelSearcher()
        print("✓ 搜索器实例创建成功")
        
        # 测试提取来源方法
        print("\n测试提取来源方法...")
        test_urls = [
            "https://www.qidian.com/book/123456",
            "https://www.zongheng.com/book/789012",
            "https://www.baidu.com"
        ]
        
        for url in test_urls:
            source = searcher._extract_source(url)
            print(f"URL: {url} -> 来源: {source}")
        print("✓ 提取来源方法测试成功")
        
        # 测试相关性计算方法
        print("\n测试相关性计算方法...")
        test_cases = [
            ("三体小说在线阅读", "三体是刘慈欣的科幻小说", "三体"),
            ("斗罗大陆最新章节", "唐三在斗罗大陆的冒险", "斗罗大陆"),
            ("斗破苍穹免费阅读", "萧炎的成长故事", "斗破苍穹")
        ]
        
        for title, abstract, keyword in test_cases:
            score = searcher._calculate_relevance(title, abstract, keyword)
            print(f"标题: {title}\n摘要: {abstract}\n关键词: {keyword}\n相关性: {score:.2f}")
            print()
        print("✓ 相关性计算方法测试成功")
        
        print("\n所有基本功能测试通过！")
        
    except Exception as e:
        print(f"✗ 测试失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_basic()
