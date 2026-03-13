#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试小说内容提取功能
"""

import logging
from src.novel_searcher.baidu_searcher import BaiduNovelSearcher

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_extract():
    """测试小说内容提取功能"""
    print("测试小说内容提取功能")
    print("============================================================")
    
    # 创建搜索器实例
    searcher = BaiduNovelSearcher()
    
    # 测试搜索
    novel_name = "三体"
    print(f"搜索小说: {novel_name}")
    print("-" * 50)
    
    # 执行搜索
    results = searcher.search_novel(novel_name, max_results=3)
    
    if results:
        print(f"找到 {len(results)} 个相关结果：")
        print("=" * 80)
        
        for i, result in enumerate(results, 1):
            print(f"{i}. {result['title']}")
            print(f"   来源：{result['source']}")
            print(f"   链接：{result['link']}")
            print(f"   相关性：{result['relevance_score']:.2f}")
            print()
        
        # 尝试提取第一个结果的内容
        first_result = results[0]
        print(f"\n正在提取第一个结果的内容：")
        print(f"标题：{first_result['title']}")
        print(f"链接：{first_result['link']}")
        print("-" * 50)
        
        # 提取小说内容
        novel_info = searcher.extract_novel_content(first_result['link'])
        
        if novel_info:
            print("\n提取成功！")
            print(f"标题：{novel_info.get('title', '未知')}")
            if 'author' in novel_info:
                print(f"作者：{novel_info['author']}")
            if 'chapter' in novel_info:
                print(f"章节：{novel_info['chapter']}")
            if 'content' in novel_info:
                content_preview = novel_info['content'][:300] + "..." if len(novel_info['content']) > 300 else novel_info['content']
                print(f"内容预览：{content_preview}")
        else:
            print("\n提取失败，可能被网站反爬机制拦截")
    else:
        print("未找到相关结果，可能被百度反爬机制拦截")
    
    print("\n测试完成！")

if __name__ == "__main__":
    test_extract()
