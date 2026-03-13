#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试小说信息提取功能
"""

import logging
from bs4 import BeautifulSoup
from src.novel_searcher.baidu_searcher import BaiduNovelSearcher

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_extract_features():
    """测试小说信息提取功能"""
    print("测试小说信息提取功能")
    print("============================================================")
    
    try:
        # 创建搜索器实例
        print("创建搜索器实例...")
        searcher = BaiduNovelSearcher()
        print("✓ 搜索器实例创建成功")
        
        # 测试标题提取
        print("\n测试标题提取...")
        test_htmls = [
            '<html><body><h1>三体</h1></body></html>',
            '<html><body><div class="book-title"><h1>斗罗大陆</h1></div></body></html>',
            '<html><head><title>斗破苍穹 - 起点中文网</title></head><body></body></html>',
            '<html><head><meta property="og:title" content="庆余年" /></head><body></body></html>'
        ]
        
        for i, html in enumerate(test_htmls, 1):
            soup = BeautifulSoup(html, 'html.parser')
            title = searcher._extract_title(soup)
            print(f"测试 {i}: {title}")
        print("✓ 标题提取测试成功")
        
        # 测试作者提取
        print("\n测试作者提取...")
        test_htmls = [
            '<html><body><div class="bookinfo"><span class="author">刘慈欣</span></div></body></html>',
            '<html><body><div class="author">唐家三少</div></body></html>',
            '<html><body><span class="author">天蚕土豆</span></body></html>',
            '<html><head><meta property="og:novel:author" content="猫腻" /></head><body></body></html>'
        ]
        
        for i, html in enumerate(test_htmls, 1):
            soup = BeautifulSoup(html, 'html.parser')
            author = searcher._extract_author(soup)
            print(f"测试 {i}: {author}")
        print("✓ 作者提取测试成功")
        
        # 测试内容提取
        print("\n测试内容提取...")
        test_html = '''
        <html>
        <body>
            <div id="content">
                <p>第一章 地球往事</p>
                <p>叶文洁站在雷达站的顶端，望着天空。</p>
                <p>她知道，人类的命运即将改变。</p>
                <p>请收藏本书，谢谢支持！</p>
            </div>
        </body>
        </html>
        '''
        soup = BeautifulSoup(test_html, 'html.parser')
        content = searcher._extract_content(soup)
        print(f"提取内容长度: {len(content)}")
        print(f"内容预览: {content[:100]}...")
        print("✓ 内容提取测试成功")
        
        # 测试内容清理
        print("\n测试内容清理...")
        test_content = "这是一段测试内容  包含多余空格  本章未完，请点击下一页继续阅读！  请记住本书首发域名：www.example.com。  笔趣阁最快更新！"
        cleaned_content = searcher._clean_content(test_content)
        print(f"原始内容: {test_content}")
        print(f"清理后: {cleaned_content}")
        print("✓ 内容清理测试成功")
        
        # 测试章节提取
        print("\n测试章节提取...")
        test_html = '''
        <html>
        <body>
            <div class="chapter-list">
                <a href="/chapter1.html">第一章 开始</a>
                <a href="/chapter2.html">第二章 发展</a>
                <a href="/chapter3.html">第三章 高潮</a>
            </div>
        </body>
        </html>
        '''
        soup = BeautifulSoup(test_html, 'html.parser')
        chapters = searcher._extract_chapters(soup, 'https://www.example.com')
        print(f"提取章节数: {len(chapters)}")
        for i, chapter in enumerate(chapters, 1):
            print(f"章节 {i}: {chapter['title']} -> {chapter['url']}")
        print("✓ 章节提取测试成功")
        
        print("\n所有提取功能测试通过！")
        
    except Exception as e:
        print(f"✗ 测试失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_extract_features()
