#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试百度小说搜索功能
"""

import logging
from src.novel_searcher.baidu_searcher import BaiduNovelSearcher

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_search():
    """测试搜索功能"""
    print("测试百度小说搜索功能")
    print("============================================================")
    
    # 创建搜索器实例
    searcher = BaiduNovelSearcher()
    
    # 测试搜索
    novel_name = "三体"
    print(f"搜索小说: {novel_name}")
    print("-" * 50)
    
    # 执行搜索
    results = searcher.search_novel(novel_name, max_results=5)
    
    # 显示结果
    if results:
        print(f"找到 {len(results)} 个相关结果：")
        print("=" * 80)
        for i, result in enumerate(results, 1):
            print(f"{i}. {result['title']}")
            print(f"   链接：{result['link']}")
            print(f"   来源：{result['source']}")
            print(f"   相关性：{result['relevance_score']:.2f}")
            if result['abstract']:
                print(f"   摘要：{result['abstract'][:100]}...")
            print("-" * 80)
    else:
        print("未找到相关结果，可能被百度反爬机制拦截")
    
    print("搜索完成！")

if __name__ == "__main__":
    test_search()
