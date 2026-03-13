#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
小说API客户端（备用方案）
"""

import requests
import json
import time
from typing import Dict, List, Optional
import logging

from config import config

logger = logging.getLogger(__name__)

class NovelAPIClient:
    """小说API客户端（使用第三方API）"""
    
    def __init__(self):
        # 这里可以使用一些公开的小说API
        # 注意：实际使用时需要替换为有效的API密钥
        self.apis = {
            'biquge': 'http://api.biquge.com/api/',
            'zhuishu': 'http://api.zhuishushenqi.com/',
            'book': 'http://api.book.com/'
        }
        
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept': 'application/json',
        }
        
        self.timeout = 10
        self.session = requests.Session()
    
    def search_via_api(self, novel_name: str, source: str = 'biquge') -> Optional[Dict]:
        """
        通过API搜索小说
        
        Args:
            novel_name: 小说名称
            source: API来源
            
        Returns:
            搜索结果
        """
        logger.info(f"通过API搜索小说: {novel_name} [{source}]")
        
        try:
            if source == 'biquge':
                return self._search_biquge(novel_name)
            elif source == 'zhuishu':
                return self._search_zhuishu(novel_name)
            else:
                logger.warning(f"不支持的API来源: {source}")
                return None
                
        except Exception as e:
            logger.error(f"API搜索失败: {e}")
            return None
    
    def _search_biquge(self, novel_name: str) -> Optional[Dict]:
        """搜索笔趣阁API"""
        try:
            url = f"{self.apis['biquge']}search"
            params = {
                'keyword': novel_name,
                'page': 1,
                'size': 10
            }
            
            response = self.session.get(url, params=params, headers=self.headers, timeout=self.timeout)
            response.raise_for_status()
            
            data = response.json()
            
            if data.get('code') == 200 and data.get('data'):
                books = data['data'].get('books', [])
                
                results = []
                for book in books[:5]:  # 只取前5个结果
                    results.append({
                        'title': book.get('title', ''),
                        'author': book.get('author', ''),
                        'cover': book.get('cover', ''),
                        'intro': book.get('intro', '')[:100],
                        'category': book.get('category', ''),
                        'word_count': book.get('wordCount', 0),
                        'source': 'biquge'
                    })
                
                return {
                    'success': True,
                    'count': len(results),
                    'results': results
                }
            
            return None
            
        except Exception as e:
            logger.error(f"笔趣阁API搜索失败: {e}")
            return None
    
    def _search_zhuishu(self, novel_name: str) -> Optional[Dict]:
        """搜索追书神器API"""
        try:
            url = f"{self.apis['zhuishu']}book/fuzzy-search"
            params = {
                'query': novel_name,
                'start': 0,
                'limit': 10
            }
            
            response = self.session.get(url, params=params, headers=self.headers, timeout=self.timeout)
            response.raise_for_status()
            
            data = response.json()
            
            if data.get('ok') and data.get('books'):
                books = data['books']
                
                results = []
                for book in books[:5]:
                    results.append({
                        'title': book.get('title', ''),
                        'author': book.get('author', ''),
                        'cover': f"http://statics.zhuishushenqi.com{book.get('cover', '')}",
                        'shortIntro': book.get('shortIntro', '')[:100],
                        'majorCate': book.get('majorCate', ''),
                        'minorCate': book.get('minorCate', ''),
                        'wordCount': book.get('wordCount', 0),
                        'source': 'zhuishu'
                    })
                
                return {
                    'success': True,
                    'count': len(results),
                    'results': results
                }
            
            return None
            
        except Exception as e:
            logger.error(f"追书神器API搜索失败: {e}")
            return None
    
    def get_book_detail(self, book_id: str, source: str = 'biquge') -> Optional[Dict]:
        """
        获取书籍详情
        
        Args:
            book_id: 书籍ID
            source: API来源
            
        Returns:
            书籍详情
        """
        try:
            if source == 'biquge':
                url = f"{self.apis['biquge']}book/{book_id}"
            elif source == 'zhuishu':
                url = f"{self.apis['zhuishu']}book/{book_id}"
            else:
                return None
            
            response = self.session.get(url, headers=self.headers, timeout=self.timeout)
            response.raise_for_status()
            
            data = response.json()
            return data
            
        except Exception as e:
            logger.error(f"获取书籍详情失败: {e}")
            return None
    
    def get_chapters(self, book_id: str, source: str = 'biquge') -> Optional[List[Dict]]:
        """
        获取章节列表
        
        Args:
            book_id: 书籍ID
            source: API来源
            
        Returns:
            章节列表
        """
        try:
            if source == 'biquge':
                url = f"{self.apis['biquge']}book/{book_id}/chapters"
            elif source == 'zhuishu':
                url = f"{self.apis['zhuishu']}mix-atoc/{book_id}"
            else:
                return None
            
            response = self.session.get(url, headers=self.headers, timeout=self.timeout)
            response.raise_for_status()
            
            data = response.json()
            
            if source == 'biquge' and data.get('code') == 200:
                return data.get('data', {}).get('chapters', [])
            elif source == 'zhuishu' and data.get('ok'):
                return data.get('mixToc', {}).get('chapters', [])
            
            return None
            
        except Exception as e:
            logger.error(f"获取章节列表失败: {e}")
            return None
    
    def get_chapter_content(self, chapter_link: str, source: str = 'biquge') -> Optional[str]:
        """
        获取章节内容
        
        Args:
            chapter_link: 章节链接
            source: API来源
            
        Returns:
            章节内容
        """
        try:
            if source == 'biquge':
                url = f"{self.apis['biquge']}chapter"
                params = {'link': chapter_link}
            elif source == 'zhuishu':
                url = f"{self.apis['zhuishu']}chapter/{chapter_link}"
                params = None
            else:
                return None
            
            response = self.session.get(url, params=params, headers=self.headers, timeout=self.timeout)
            response.raise_for_status()
            
            data = response.json()
            
            if source == 'biquge' and data.get('code') == 200:
                return data.get('data', {}).get('content', '')
            elif source == 'zhuishu' and data.get('ok'):
                return data.get('chapter', {}).get('body', '')
            
            return None
            
        except Exception as e:
            logger.error(f"获取章节内容失败: {e}")
            return None
    
    def search_novel(self, novel_name: str, max_results: int = 10) -> List[Dict]:
        """
        搜索小说（兼容接口）
        
        Args:
            novel_name: 小说名称
            max_results: 最大结果数
            
        Returns:
            搜索结果列表
        """
        logger.info(f"使用API搜索小说: {novel_name}")
        
        # 尝试所有API来源
        sources = ['biquge', 'zhuishu']
        
        for source in sources:
            try:
                result = self.search_via_api(novel_name, source)
                if result and result.get('success'):
                    # 转换为标准格式
                    formatted_results = []
                    for book in result['results']:
                        formatted_result = {
                            'title': book.get('title', '未知标题'),
                            'link': f"{self.apis[source]}book/{book.get('id', '')}",
                            'abstract': book.get('intro', '') or book.get('shortIntro', ''),
                            'source': source,
                            'relevance_score': 0.8,  # 默认相关性分数
                            'is_novel_site': True
                        }
                        formatted_results.append(formatted_result)
                    
                    logger.info(f"API {source} 搜索成功，找到 {len(formatted_results)} 个结果")
                    return formatted_results[:max_results]
                
            except Exception as e:
                logger.warning(f"API {source} 搜索失败: {e}")
        
        # 如果所有API都失败，返回空列表
        logger.warning(f"所有API搜索失败: {novel_name}")
        return []
    
    def extract_novel_content(self, url: str, max_retries: int = 3) -> Optional[Dict]:
        """
        从小说API提取内容
        
        Args:
            url: 小说页面URL
            max_retries: 最大重试次数
            
        Returns:
            小说内容字典
        """
        logger.info(f"使用API提取小说内容: {url}")
        
        # 尝试从URL中提取书籍ID和来源
        book_id = ""
        source = "biquge"
        
        # 简单的URL解析
        if 'biquge' in url:
            source = 'biquge'
            # 从URL中提取书籍ID
            import re
            match = re.search(r'book/(\d+)', url)
            if match:
                book_id = match.group(1)
        elif 'zhuishu' in url:
            source = 'zhuishu'
            match = re.search(r'book/(\w+)', url)
            if match:
                book_id = match.group(1)
        
        if book_id:
            # 尝试获取书籍详情
            book_detail = self.get_book_detail(book_id, source)
            if book_detail:
                # 构建小说信息
                novel_info = {
                    'title': book_detail.get('title', '未知小说'),
                    'author': book_detail.get('author', '未知作者'),
                    'url': url,
                    'content': book_detail.get('intro', '') or book_detail.get('shortIntro', ''),
                    'word_count': book_detail.get('wordCount', 0),
                    'chapters': [],
                    'extracted_at': time.strftime("%Y-%m-%d %H:%M:%S")
                }
                
                # 尝试获取章节列表
                chapters = self.get_chapters(book_id, source)
                if chapters:
                    # 处理章节信息
                    processed_chapters = []
                    for chapter in chapters[:5]:  # 只处理前5章
                        chapter_info = {
                            'title': chapter.get('title', '未知章节'),
                            'link': chapter.get('link', '') or chapter.get('href', '')
                        }
                        
                        # 尝试获取章节内容
                        chapter_link = chapter_info['link']
                        if chapter_link:
                            chapter_content = self.get_chapter_content(chapter_link, source)
                            if chapter_content:
                                chapter_info['content'] = chapter_content[:500]  # 只保留前500字
                        
                        processed_chapters.append(chapter_info)
                    
                    novel_info['chapters'] = processed_chapters
                
                logger.info(f"API {source} 提取成功")
                return novel_info
        
        # 如果提取失败，返回None
        logger.warning(f"API提取失败: {url}")
        return None
    
    def search_web(self, novel_name: str) -> List[Dict[str, str]]:
        """
        使用API搜索小说（兼容接口）
        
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
                "description": result['abstract'],
                "url": result['link']
            })
        
        return formatted_results

# 测试代码
if __name__ == "__main__":
    client = NovelAPIClient()
    
    # 测试搜索功能
    print("测试搜索功能...")
    results = client.search_novel("三体", max_results=5)
    print(f"找到 {len(results)} 个结果")
    for i, result in enumerate(results, 1):
        print(f"{i}. {result['title']}")
        print(f"   链接: {result['link']}")
        print(f"   来源: {result['source']}")
        print(f"   相关性: {result['relevance_score']:.2f}")
        print()
    
    # 测试内容提取功能
    if results:
        print("测试内容提取功能...")
        novel_info = client.extract_novel_content(results[0]['link'])
        if novel_info:
            print(f"标题: {novel_info['title']}")
            print(f"作者: {novel_info['author']}")
            print(f"内容长度: {novel_info['word_count']} 字")
            if novel_info.get('chapters'):
                print(f"章节数: {len(novel_info['chapters'])}")
        else:
            print("提取失败")
    
    # 测试特定API搜索
    print("\n测试笔趣阁API搜索...")
    biquge_result = client.search_via_api("三体", source='biquge')
    if biquge_result and biquge_result.get('success'):
        print(f"笔趣阁API找到 {biquge_result['count']} 个结果")
        for i, book in enumerate(biquge_result['results'], 1):
            print(f"{i}. {book['title']} - {book['author']}")
    else:
        print("笔趣阁API搜索失败")
    
    print("\n测试追书神器API搜索...")
    zhuishu_result = client.search_via_api("三体", source='zhuishu')
    if zhuishu_result and zhuishu_result.get('success'):
        print(f"追书神器API找到 {zhuishu_result['count']} 个结果")
        for i, book in enumerate(zhuishu_result['results'], 1):
            print(f"{i}. {book['title']} - {book['author']}")
    else:
        print("追书神器API搜索失败")
