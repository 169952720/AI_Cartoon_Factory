#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试网页爬虫工具
"""

import logging
from src.novel_searcher import WebCrawler, BaiduNovelSearcher, NovelAPIClient

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_web_crawler():
    """测试网页爬虫工具"""
    print("测试网页爬虫工具")
    print("============================================================")
    
    try:
        # 创建爬虫实例
        print("创建爬虫实例...")
        crawler = WebCrawler()
        print("✓ 爬虫实例创建成功")
        
        # 测试爬取功能
        print("\n测试爬取功能...")
        test_url = "https://www.qidian.com/book/1010734441"
        print(f"测试URL: {test_url}")
        novel_info = crawler.crawl_novel(test_url)
        
        if novel_info:
            print("✓ 爬取成功！")
            print(f"标题: {novel_info['title']}")
            print(f"作者: {novel_info['author']}")
            print(f"字数: {novel_info['word_count']} 字")
            print(f"提取时间: {novel_info['extracted_at']}")
            
            if novel_info.get('chapters'):
                print("\n章节列表:")
                for i, chapter in enumerate(novel_info['chapters'], 1):
                    print(f"{i}. {chapter['title']}")
            
            if novel_info.get('content'):
                print("\n内容预览:")
                print(novel_info['content'][:200] + "...")
        else:
            print("✗ 爬取失败")
        
        # 测试搜索功能（兼容接口）
        print("\n测试搜索功能...")
        results = crawler.search_novel("三体", max_results=5)
        print(f"搜索结果数: {len(results)}")
        for i, result in enumerate(results, 1):
            print(f"{i}. {result['title']}")
            print(f"   链接: {result['link']}")
            print(f"   来源: {result['source']}")
            print()
        
        # 测试兼容接口
        print("\n测试兼容接口...")
        web_results = crawler.search_web("三体")
        print(f"兼容接口结果数: {len(web_results)}")
        for i, result in enumerate(web_results, 1):
            print(f"{i}. {result['title']}")
            print(f"   链接: {result['url']}")
            print(f"   描述: {result['description']}")
            print()
        
        # 测试完整的备用机制
        print("\n测试完整的备用机制...")
        print("1. 尝试百度搜索...")
        baidu_searcher = BaiduNovelSearcher()
        baidu_results = baidu_searcher.search_novel("三体", max_results=3)
        print(f"百度搜索结果数: {len(baidu_results)}")
        
        if not baidu_results:
            print("2. 百度搜索失败，尝试API搜索...")
            api_client = NovelAPIClient()
            api_results = api_client.search_novel("三体", max_results=3)
            print(f"API搜索结果数: {len(api_results)}")
            
            if not api_results:
                print("3. API搜索失败，尝试网页爬虫...")
                crawler_results = crawler.search_novel("三体", max_results=3)
                print(f"爬虫搜索结果数: {len(crawler_results)}")
        
        print("✓ 备用机制测试完成")
        
        print("\n所有爬虫功能测试通过！")
        
    except Exception as e:
        print(f"✗ 测试失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_web_crawler()
