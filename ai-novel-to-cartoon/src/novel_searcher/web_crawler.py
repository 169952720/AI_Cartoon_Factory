#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
网页爬虫工具
"""

import requests
import re
import time
from typing import Dict, List, Optional, Set
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
import logging

import sys
sys.path.append('..')
sys.path.append('..\\..')

from config import config

logger = logging.getLogger(__name__)

class WebCrawler:
    """网页爬虫"""
    
    def __init__(self, max_depth: int = 2, delay: float = 1.0):
        self.max_depth = max_depth
        self.delay = delay
        self.visited_urls: Set[str] = set()
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
        }
    
    def crawl_novel_site(self, start_url: str, novel_keywords: List[str] = None) -> List[Dict]:
        """
        爬取小说网站
        
        Args:
            start_url: 起始URL
            novel_keywords: 小说关键词
            
        Returns:
            找到的小说页面列表
        """
        if novel_keywords is None:
            novel_keywords = ['小说', '章节', '阅读', '正文']
        
        logger.info(f"开始爬取: {start_url}")
        
        novels = []
        to_visit = [(start_url, 0)]  # (url, depth)
        
        while to_visit and len(novels) < 20:  # 最多收集20个
            url, depth = to_visit.pop(0)
            
            if depth > self.max_depth:
                continue
            
            if url in self.visited_urls:
                continue
            
            try:
                # 访问页面
                page_data = self._fetch_page(url)
                if not page_data:
                    continue
                
                self.visited_urls.add(url)
                
                # 分析页面
                is_novel_page = self._is_novel_page(page_data['content'], novel_keywords)
                
                if is_novel_page:
                    novel_info = self._extract_novel_info(page_data['content'], url)
                    if novel_info:
                        novels.append(novel_info)
                        logger.info(f"找到小说页面: {novel_info.get('title', url)}")
                
                # 提取链接
                if depth < self.max_depth:
                    links = self._extract_links(page_data['content'], url)
                    for link in links:
                        if link not in self.visited_urls:
                            to_visit.append((link, depth + 1))
                
                # 延迟防止被封
                time.sleep(self.delay)
                
            except Exception as e:
                logger.error(f"爬取失败 {url}: {e}")
                continue
        
        logger.info(f"爬取完成，找到 {len(novels)} 个小说页面")
        return novels
    
    def _fetch_page(self, url: str) -> Optional[Dict]:
        """获取页面内容"""
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            response.encoding = 'utf-8'
            
            return {
                'url': url,
                'content': response.text,
                'status_code': response.status_code
            }
        except Exception as e:
            logger.debug(f"获取页面失败 {url}: {e}")
            return None
    
    def _is_novel_page(self, html: str, keywords: List[str]) -> bool:
        """判断是否为小说页面"""
        soup = BeautifulSoup(html, 'html.parser')
        
        # 检查标题
        title = soup.title.string if soup.title else ""
        title_lower = title.lower()
        
        # 检查正文
        text = soup.get_text().lower()
        
        # 检查关键词
        for keyword in keywords:
            if keyword in title_lower or keyword in text:
                return True
        
        # 检查常见小说页面特征
        novel_selectors = [
            'div#content',
            'div.chapter-content',
            'div.book-content',
            'div.read-content',
            'div#novelcontent',
            'div#BookText'
        ]
        
        for selector in novel_selectors:
            if soup.select_one(selector):
                return True
        
        return False
    
    def _extract_novel_info(self, html: str, url: str) -> Optional[Dict]:
        """提取小说信息"""
        soup = BeautifulSoup(html, 'html.parser')
        
        # 提取标题
        title = soup.title.string if soup.title else ""
        title = title.strip()
        
        if not title or len(title) < 2:
            title = "未知小说"
        
        # 提取正文
        content_selectors = [
            'div#content',
            'div.content',
            'div.chapter-content',
            'div.read-content',
            'div.book-content',
            'div#chaptercontent',
            'div#htmlContent',
            'div#BookText',
            'div#novelcontent',
            'article'
        ]
        
        content = ""
        for selector in content_selectors:
            element = soup.select_one(selector)
            if element:
                content = element.get_text(separator='\n')
                break
        
        if not content:
            return None
        
        # 清理内容
        content = re.sub(r'\s+', ' ', content)
        content = content.strip()
        
        if len(content) < 100:  # 内容太短，可能不是正文
            return None
        
        return {
            'title': title,
            'url': url,
            'content': content[:3000],  # 限制长度
            'word_count': len(content)
        }
    
    def _extract_links(self, html: str, base_url: str) -> List[str]:
        """提取页面中的链接"""
        soup = BeautifulSoup(html, 'html.parser')
        links = []
        
        for a_tag in soup.find_all('a', href=True):
            href = a_tag['href']
            # 处理相对链接
            if href.startswith('/'):
                full_url = urljoin(base_url, href)
            elif href.startswith('http'):
                full_url = href
            else:
                continue
            
            # 过滤非HTTP链接
            if not full_url.startswith('http'):
                continue
            
            # 过滤常见非内容链接
            if any(exclude in full_url for exclude in ['javascript:', 'mailto:', '#', '?share=', '.css', '.js', '.png', '.jpg', '.gif']):
                continue
            
            # 确保是同一域名
            base_domain = urlparse(base_url).netloc
            link_domain = urlparse(full_url).netloc
            
            if base_domain == link_domain:
                links.append(full_url)
        
        return list(set(links))  # 去重
    
    def search_novel(self, novel_name: str, max_results: int = 10) -> List[Dict]:
        """
        搜索小说（兼容接口）
        
        Args:
            novel_name: 小说名称
            max_results: 最大结果数
            
        Returns:
            搜索结果列表
        """
        logger.info(f"使用爬虫搜索小说: {novel_name}")
        
        # 这里可以实现基于爬虫的搜索
        # 暂时返回空列表，因为主要功能是爬取内容
        return []
    
    def search_web(self, novel_name: str) -> List[Dict[str, str]]:
        """
        使用爬虫搜索小说（兼容接口）
        
        Args:
            novel_name: 小说名称
            
        Returns:
            搜索结果列表
        """
        results = self.search_novel(novel_name)
        
        # 转换为旧格式
        formatted_results = []
        for result in results:
            formatted_results.append({
                "title": result['title'],
                "author": "",
                "description": result.get('abstract', ''),
                "url": result['link']
            })
        
        return formatted_results
    
    def crawl_novel(self, url: str, max_retries: int = 3) -> Optional[Dict]:
        """
        爬取小说内容（兼容旧接口）
        
        Args:
            url: 小说页面URL
            max_retries: 最大重试次数
            
        Returns:
            小说内容字典
        """
        logger.info(f"爬取小说: {url}")
        
        # 使用新的爬取方法
        novels = self.crawl_novel_site(url)
        
        if novels:
            # 返回第一个结果
            novel_info = novels[0]
            # 添加提取时间
            novel_info['extracted_at'] = time.strftime("%Y-%m-%d %H:%M:%S")
            # 添加作者字段（如果不存在）
            if 'author' not in novel_info:
                novel_info['author'] = "未知作者"
            # 添加章节字段（如果不存在）
            if 'chapters' not in novel_info:
                novel_info['chapters'] = []
            logger.info(f"成功爬取小说: {novel_info.get('title', '未知')}")
            return novel_info
        
        return None

# 测试代码
if __name__ == "__main__":
    crawler = WebCrawler()
    
    # 测试爬取功能
    test_url = "https://www.qidian.com/book/1010734441"
    print(f"测试爬取小说: {test_url}")
    novel_info = crawler.crawl_novel_site(test_url)
    
    if novel_info:
        print(f"找到 {len(novel_info)} 个小说页面")
        for i, info in enumerate(novel_info, 1):
            print(f"\n{i}. 标题: {info['title']}")
            print(f"   链接: {info['url']}")
            print(f"   字数: {info['word_count']} 字")
            
            if info.get('content'):
                print(f"   内容预览: {info['content'][:100]}...")
    else:
        print("爬取失败")
