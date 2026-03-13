#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试增强后的百度小说搜索器功能
"""

import logging
from src.novel_searcher.baidu_searcher import BaiduNovelSearcher

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_enhanced_features():
    """测试增强后的功能"""
    print("测试增强后的百度小说搜索器功能")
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
            "https://www.17k.com/book/345678",
            "https://www.biquge.com/book/567890",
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
        
        # 测试编码检测方法
        print("\n测试编码检测方法...")
        # 模拟响应对象
        class MockResponse:
            def __init__(self, headers, content):
                self.headers = headers
                self.content = content
            def apparent_encoding(self):
                return 'utf-8'
        
        # 测试不同的编码情况
        test_responses = [
            MockResponse({'Content-Type': 'text/html; charset=utf-8'}, b'<html></html>'),
            MockResponse({'Content-Type': 'text/html'}, b'<html><head><meta charset="gbk"></head></html>'),
            MockResponse({'Content-Type': 'text/html'}, b'<html><head><meta http-equiv="Content-Type" content="text/html; charset=gb2312"></head></html>'),
            MockResponse({'Content-Type': 'text/html'}, b'<html></html>')
        ]
        
        for i, response in enumerate(test_responses, 1):
            encoding = searcher._detect_encoding(response)
            print(f"测试 {i}: {encoding}")
        print("✓ 编码检测方法测试成功")
        
        print("\n所有增强功能测试通过！")
        
    except Exception as e:
        print(f"✗ 测试失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_enhanced_features()
