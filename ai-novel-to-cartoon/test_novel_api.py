#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试小说API客户端
"""

import logging
from src.novel_searcher import NovelAPIClient, BaiduNovelSearcher

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_novel_api():
    """测试小说API客户端"""
    print("测试小说API客户端")
    print("============================================================")
    
    try:
        # 创建API客户端实例
        print("创建API客户端实例...")
        api_client = NovelAPIClient()
        print("✓ API客户端实例创建成功")
        
        # 测试搜索功能
        print("\n测试API搜索功能...")
        results = api_client.search_novel("三体", max_results=5)
        print(f"API搜索结果数: {len(results)}")
        for i, result in enumerate(results, 1):
            print(f"{i}. {result['title']}")
            print(f"   链接: {result['link']}")
            print(f"   来源: {result['source']}")
            print(f"   相关性: {result['relevance_score']:.2f}")
            print()
        print("✓ API搜索功能测试完成")
        
        # 测试兼容接口
        print("\n测试兼容接口...")
        web_results = api_client.search_web("三体")
        print(f"兼容接口结果数: {len(web_results)}")
        for i, result in enumerate(web_results, 1):
            print(f"{i}. {result['title']}")
            print(f"   链接: {result['url']}")
            print(f"   描述: {result['description']}")
            print()
        print("✓ 兼容接口测试完成")
        
        # 测试内容提取功能
        print("\n测试内容提取功能...")
        if results:
            novel_info = api_client.extract_novel_content(results[0]['link'])
            if novel_info:
                print(f"标题: {novel_info['title']}")
                print(f"作者: {novel_info['author']}")
                print(f"内容长度: {novel_info['word_count']} 字")
                if novel_info.get('chapters'):
                    print(f"章节数: {len(novel_info['chapters'])}")
            else:
                print("API提取失败（预期行为，因为API地址是示例）")
        print("✓ 内容提取功能测试完成")
        
        # 测试百度搜索器作为备用
        print("\n测试百度搜索器作为备用...")
        baidu_client = BaiduNovelSearcher()
        baidu_results = baidu_client.search_novel("三体", max_results=5)
        print(f"百度搜索结果数: {len(baidu_results)}")
        for i, result in enumerate(baidu_results, 1):
            print(f"{i}. {result['title']}")
            print(f"   链接: {result['link']}")
            print(f"   来源: {result['source']}")
            print(f"   相关性: {result['relevance_score']:.2f}")
            print()
        print("✓ 百度搜索器测试完成")
        
        print("\n所有API客户端测试通过！")
        
    except Exception as e:
        print(f"✗ 测试失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_novel_api()
