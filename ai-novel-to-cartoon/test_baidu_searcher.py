#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试百度小说搜索器
"""

import logging
from src.novel_searcher.baidu_searcher import BaiduNovelSearcher

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_baidu_searcher():
    """测试百度小说搜索器"""
    print("测试百度小说搜索器")
    print("============================================================")
    
    # 创建搜索器实例
    searcher = BaiduNovelSearcher()
    
    # 测试搜索功能
    test_novels = ["三体", "斗破苍穹", "斗罗大陆"]
    
    for novel_name in test_novels:
        print(f"\n搜索小说: {novel_name}")
        print("-" * 50)
        
        # 测试 search_novel 方法
        results = searcher.search_novel(novel_name, max_results=5)
        
        print(f"找到 {len(results)} 个相关结果:")
        for i, result in enumerate(results, 1):
            print(f"{i}. {result['title']}")
            print(f"   链接: {result['link']}")
            print(f"   来源: {result['source']}")
            print(f"   相关性: {result['relevance_score']:.2f}")
            print(f"   小说网站: {'是' if result['is_novel_site'] else '否'}")
            if result['abstract']:
                print(f"   摘要: {result['abstract'][:100]}...")
            print()
        
        # 测试 search_web 方法（向后兼容）
        web_results = searcher.search_web(novel_name)
        print(f"\n兼容模式搜索结果 ({len(web_results)} 个):")
        for i, result in enumerate(web_results[:3], 1):
            print(f"{i}. {result['title']}")
            print(f"   链接: {result['url']}")
            if result['description']:
                print(f"   描述: {result['description'][:100]}...")
            print()

if __name__ == "__main__":
    test_baidu_searcher()
