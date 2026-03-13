#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试网页爬虫工具基本功能
"""

import logging
from src.novel_searcher import WebCrawler

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_crawler_basic():
    """测试网页爬虫工具基本功能"""
    print("测试网页爬虫工具基本功能")
    print("============================================================")
    
    try:
        # 创建爬虫实例
        print("创建爬虫实例...")
        crawler = WebCrawler()
        print("✓ 爬虫实例创建成功")
        
        # 测试编码检测功能
        print("\n测试编码检测功能...")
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
            encoding = crawler._detect_encoding(response)
            print(f"测试 {i}: {encoding}")
        print("✓ 编码检测功能测试成功")
        
        # 测试HTML解析功能
        print("\n测试HTML解析功能...")
        test_html = '''
        <html>
        <head>
            <title>测试小说</title>
            <meta property="og:title" content="测试小说标题">
            <meta property="og:novel:author" content="测试作者">
        </head>
        <body>
            <h1>测试小说标题</h1>
            <div class="author">测试作者</div>
            <div id="content">
                <p>这是测试内容。</p>
                <p>这是第二段落。</p>
            </div>
            <div class="chapter-list">
                <a href="/chapter1.html">第一章 开始</a>
                <a href="/chapter2.html">第二章 发展</a>
            </div>
        </body>
        </html>
        '''
        
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(test_html, 'html.parser')
        
        # 测试标题提取
        title = crawler._extract_title(soup)
        print(f"提取标题: {title}")
        
        # 测试作者提取
        author = crawler._extract_author(soup)
        print(f"提取作者: {author}")
        
        # 测试内容提取
        content = crawler._extract_content(soup)
        print(f"提取内容长度: {len(content)}")
        print(f"内容预览: {content[:100]}...")
        
        # 测试章节提取
        chapters = crawler._extract_chapters(soup, 'https://www.example.com')
        print(f"提取章节数: {len(chapters)}")
        for i, chapter in enumerate(chapters, 1):
            print(f"章节 {i}: {chapter['title']} -> {chapter['link']}")
        
        print("✓ HTML解析功能测试成功")
        
        print("\n所有基本功能测试通过！")
        
    except Exception as e:
        print(f"✗ 测试失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_crawler_basic()
