"""
百度小说搜索器
"""

import requests
import json
import re
import time
from typing import Dict, List, Optional, Tuple
from urllib.parse import quote, urlparse
from bs4 import BeautifulSoup
import logging

from config import config
from src.utils.file_manager import FileManager

logger = logging.getLogger(__name__)

class BaiduNovelSearcher:
    """百度小说搜索器"""
    
    def __init__(self):
        self.base_url = "https://www.baidu.com/s"
        self.headers_list = [
            {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                'Accept-Language': 'zh-CN,zh;q=0.8,zh-TW;q=0.7,zh-HK;q=0.5,en-US;q=0.3,en;q=0.2',
                'Accept-Encoding': 'gzip, deflate, br',
                'DNT': '1',
                'Connection': 'keep-alive',
                'Upgrade-Insecure-Requests': '1',
                'Sec-Fetch-Dest': 'document',
                'Sec-Fetch-Mode': 'navigate',
                'Sec-Fetch-Site': 'same-origin',
                'Sec-Fetch-User': '?1',
                'Cache-Control': 'max-age=0',
            },
            {
                'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.6 Safari/605.1.15',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
                'Accept-Encoding': 'gzip, deflate',
                'Connection': 'keep-alive',
                'Upgrade-Insecure-Requests': '1',
            },
            {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36 Edg/119.0.0.0',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                'Accept-Language': 'zh-CN,zh;q=0.8,en-US;q=0.5,en;q=0.3',
                'Accept-Encoding': 'gzip, deflate, br',
                'Connection': 'keep-alive',
                'Upgrade-Insecure-Requests': '1',
            },
            {
                'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8',
                'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
                'Accept-Encoding': 'gzip, deflate, br',
                'Connection': 'keep-alive',
                'Upgrade-Insecure-Requests': '1',
            },
            {
                'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 16_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.6 Mobile/15E148 Safari/604.1',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
                'Accept-Encoding': 'gzip, deflate',
                'Connection': 'keep-alive',
                'Upgrade-Insecure-Requests': '1',
            }
        ]
        
        # 小说网站关键词
        self.novel_sites = [
            'qidian', 'zongheng', '17k', 'book', 'novel',
            'biquge', 'biquku', 'bxwx', 'dingdian', 'x23us',
            'xs222', 'bxwx', 'booktxt', 'paoshu8', 'x81zw',
            'biqu5200', 'biqudu', 'dingdiann', 'x81zw'
        ]
        
        self.file_manager = FileManager()
        self.timeout = 15
        self.session = requests.Session()
        # 添加初始cookies
        self.session.get('https://www.baidu.com', timeout=self.timeout)
    
    def search_novel(self, novel_name: str, max_results: int = 10) -> List[Dict]:
        """
        搜索小说
        
        Args:
            novel_name: 小说名称
            max_results: 最大结果数
            
        Returns:
            搜索结果列表
        """
        logger.info(f"搜索小说: {novel_name}")
        
        try:
            # 随机延迟
            import random
            import time
            delay = random.uniform(1, 3)
            time.sleep(delay)
            
            # 准备搜索参数
            params = {
                'wd': f'{novel_name} 小说 在线阅读',
                'rn': str(max_results),
                'ie': 'utf-8',
                'tn': random.choice(['baidulocal', 'baidu', 'haosou', 'sogou']),
                'oq': novel_name,
                'pn': str(random.randint(0, 10)),  # 随机页码
                'cl': '3',  # 分类筛选
                'ct': str(random.randint(1000000000, 9999999999)),  # 随机时间戳
            }
            
            # 随机选择headers
            headers = random.choice(self.headers_list)
            
            # 发送搜索请求
            response = self.session.get(
                self.base_url, 
                params=params, 
                headers=headers, 
                timeout=self.timeout
            )
            response.raise_for_status()
            response.encoding = 'utf-8'
            
            # 检查是否被反爬
            if '百度安全验证' in response.text or '网络不给力' in response.text or '验证' in response.text:
                logger.warning(f"搜索被百度反爬机制拦截: {novel_name}")
                # 尝试使用不同的搜索方式
                time.sleep(random.uniform(2, 4))
                # 尝试直接访问百度首页获取新的cookies
                self.session.get('https://www.baidu.com', timeout=self.timeout)
                return []
            
            # 解析搜索结果
            soup = BeautifulSoup(response.text, 'html.parser')
            results = self._parse_search_results(soup, novel_name)
            
            logger.info(f"找到 {len(results)} 个相关结果")
            return results
            
        except requests.exceptions.Timeout:
            logger.error(f"搜索超时: {novel_name}")
            return []
        except requests.exceptions.ConnectionError:
            logger.error(f"网络连接错误: {novel_name}")
            return []
        except Exception as e:
            logger.error(f"搜索失败 {novel_name}: {e}")
            return []
    
    def _parse_search_results(self, soup: BeautifulSoup, novel_name: str) -> List[Dict]:
        """解析搜索结果"""
        results = []
        
        # 尝试多种选择器
        result_selectors = [
            soup.find_all('div', class_=lambda x: x and 'result' in x.lower()),
            soup.find_all('div', class_='c-container'),
            soup.find_all('div', class_=lambda x: x and ('t' in x or 'result' in x)),
            soup.find_all('div', class_=re.compile(r'result|c-container|t-'))
        ]
        
        # 合并所有结果，去重
        all_result_divs = []
        seen_links = set()
        
        for selectors in result_selectors:
            for result in selectors:
                try:
                    # 提取标题和链接
                    title_elem = result.find('h3')
                    if not title_elem:
                        continue
                        
                    title_link = title_elem.find('a')
                    if not title_link:
                        continue
                        
                    link = title_link.get('href', '')
                    if not link or not link.startswith('http') or link in seen_links:
                        continue
                    
                    seen_links.add(link)
                    all_result_divs.append(result)
                except:
                    continue
        
        for result in all_result_divs:
            try:
                # 提取标题
                title_elem = result.find('h3')
                if not title_elem:
                    continue
                    
                title_link = title_elem.find('a')
                if not title_link:
                    continue
                    
                title = title_link.get_text().strip()
                link = title_link.get('href', '')
                
                # 过滤无效链接
                if not link or not link.startswith('http'):
                    continue
                
                # 提取摘要
                abstract = ""
                # 尝试多种摘要选择器
                abstract_selectors = [
                    result.find('div', class_=re.compile(r'c-abstract|abstract')),
                    result.find('div', class_=lambda x: x and ('abstract' in x.lower() or 'content' in x.lower())),
                    result.find('div', class_='c-span18 c-span-last'),
                    result.find('p', class_=re.compile(r'c-abstract|abstract'))
                ]
                
                for selector in abstract_selectors:
                    if selector:
                        abstract = selector.get_text().strip()[:200]
                        break
                
                # 提取来源
                source = self._extract_source(link)
                
                # 计算相关性分数
                relevance_score = self._calculate_relevance(title, abstract, novel_name)
                
                # 只保留小说相关结果
                if relevance_score > 0.3 or any(site in link for site in self.novel_sites):
                    result_data = {
                        'title': title,
                        'link': link,
                        'abstract': abstract,
                        'source': source,
                        'relevance_score': relevance_score,
                        'is_novel_site': any(site in link for site in self.novel_sites)
                    }
                    results.append(result_data)
                    
            except Exception as e:
                logger.debug(f"解析搜索结果失败: {e}")
                continue
        
        # 按相关性排序
        results.sort(key=lambda x: x['relevance_score'], reverse=True)
        
        return results[:10]  # 返回前10个结果
    
    def _extract_source(self, url: str) -> str:
        """提取来源网站"""
        try:
            parsed = urlparse(url)
            domain = parsed.netloc
            
            # 提取主域名
            if domain.startswith('www.'):
                domain = domain[4:]
            
            # 匹配常见小说网站
            site_patterns = {
                'qidian.com': '起点中文网',
                'zongheng.com': '纵横中文网',
                '17k.com': '17K小说网',
                'book.com': '书旗小说',
                'biquge.com': '笔趣阁',
                'biquku.com': '笔趣库',
                'dingdiann.com': '顶点小说',
                'x23us.com': '顶点小说',
                'paoshu8.com': '泡书吧',
                'bxwx.org': '笔下文学',
                'booktxt.net': '书本网',
                'biqu5200.com': '5200小说网',
                'biqudu.com': '笔趣读',
                'x81zw.com': '81中文网'
            }
            
            for pattern, name in site_patterns.items():
                if pattern in domain:
                    return name
            
            return domain
            
        except Exception:
            return "未知来源"
    
    def _calculate_relevance(self, title: str, abstract: str, novel_name: str) -> float:
        """计算相关性分数"""
        score = 0.0
        
        # 转换为小写方便比较
        title_lower = title.lower()
        abstract_lower = abstract.lower()
        search_lower = novel_name.lower()
        
        # 标题匹配分数
        if search_lower in title_lower:
            score += 0.5
        
        # 摘要匹配分数
        if search_lower in abstract_lower:
            score += 0.3
        
        # 关键词匹配
        keywords = ['小说', '最新章节', '免费阅读', '在线阅读', '全文阅读']
        for keyword in keywords:
            if keyword in title or keyword in abstract:
                score += 0.1
        
        return min(score, 1.0)
    
    def extract_novel_content(self, url: str, max_retries: int = 3) -> Optional[Dict]:
        """
        从小说网站提取内容
        
        Args:
            url: 小说页面URL
            max_retries: 最大重试次数
            
        Returns:
            小说内容字典
        """
        logger.info(f"提取小说内容: {url}")
        
        for attempt in range(max_retries):
            try:
                # 发送请求
                import random
                headers = random.choice(self.headers_list)
                response = self.session.get(url, headers=headers, timeout=self.timeout)
                response.raise_for_status()
                response.encoding = self._detect_encoding(response)
                
                # 解析HTML
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # 提取小说信息
                novel_info = self._extract_novel_info(soup, url)
                
                if novel_info and novel_info.get('content'):
                    logger.info(f"成功提取小说: {novel_info.get('title', '未知')}")
                    return novel_info
                
                time.sleep(1)  # 短暂延迟
                
            except requests.exceptions.Timeout:
                logger.warning(f"提取超时，尝试 {attempt + 1}/{max_retries}")
                if attempt == max_retries - 1:
                    logger.error(f"提取超时: {url}")
            except requests.exceptions.ConnectionError:
                logger.warning(f"连接错误，尝试 {attempt + 1}/{max_retries}")
                if attempt == max_retries - 1:
                    logger.error(f"连接错误: {url}")
            except Exception as e:
                logger.warning(f"提取失败，尝试 {attempt + 1}/{max_retries}: {e}")
                if attempt == max_retries - 1:
                    logger.error(f"提取失败 {url}: {e}")
        
        return None
    
    def _detect_encoding(self, response: requests.Response) -> str:
        """检测编码"""
        # 从Content-Type中提取编码
        content_type = response.headers.get('Content-Type', '').lower()
        if 'charset=' in content_type:
            encoding = content_type.split('charset=')[-1].split(';')[0].strip()
            if encoding:
                return encoding
        
        # 从HTML meta标签中提取编码
        try:
            soup = BeautifulSoup(response.content, 'html.parser', from_encoding=None)
            meta = soup.find('meta', attrs={'charset': True})
            if meta:
                return meta['charset']
            
            meta = soup.find('meta', attrs={'http-equiv': re.compile(r'content-type', re.I)})
            if meta and 'charset=' in meta.get('content', '').lower():
                encoding = meta['content'].split('charset=')[-1].strip()
                return encoding
        except:
            pass
        
        # 尝试自动检测
        try:
            if hasattr(response, 'apparent_encoding'):
                if callable(response.apparent_encoding):
                    return response.apparent_encoding()
                else:
                    return response.apparent_encoding
        except:
            pass
        
        return 'utf-8'  # 默认编码
    
    def _extract_novel_info(self, soup: BeautifulSoup, url: str) -> Optional[Dict]:
        """提取小说信息"""
        try:
            # 提取标题
            title = self._extract_title(soup)
            
            # 提取作者
            author = self._extract_author(soup)
            
            # 提取内容
            content = self._extract_content(soup)
            
            if not content:
                return None
            
            # 清理内容
            cleaned_content = self._clean_content(content)
            
            # 提取章节信息
            chapters = self._extract_chapters(soup, url)
            
            return {
                'title': title,
                'author': author,
                'url': url,
                'content': cleaned_content[:5000],  # 限制长度
                'word_count': len(cleaned_content),
                'chapters': chapters[:5],  # 只保留前5章
                'extracted_at': time.strftime("%Y-%m-%d %H:%M:%S")
            }
            
        except Exception as e:
            logger.error(f"提取小说信息失败: {e}")
            return None
    
    def _extract_title(self, soup: BeautifulSoup) -> str:
        """提取标题"""
        # 尝试多种选择器
        selectors = [
            'h1',
            'div.book-title h1',
            'div.bookinfo h1',
            'div.title h1',
            'div.name h1',
            'meta[property="og:title"]',
            'title'
        ]
        
        for selector in selectors:
            try:
                element = soup.select_one(selector)
                if element:
                    title = element.get('content') if selector.startswith('meta') else element.get_text()
                    title = title.strip()
                    if title and len(title) > 2:
                        return title
            except:
                pass
        
        return "未知小说"
    
    def _extract_author(self, soup: BeautifulSoup) -> str:
        """提取作者"""
        # 尝试多种选择器
        selectors = [
            'div.bookinfo span.author',
            'div.author',
            'span.author',
            'a[href*="author"]',
            'meta[property="og:novel:author"]',
            'meta[name="author"]'
        ]
        
        for selector in selectors:
            try:
                element = soup.select_one(selector)
                if element:
                    author = element.get('content') if selector.startswith('meta') else element.get_text()
                    author = author.strip()
                    if author and len(author) > 1:
                        return author
            except:
                pass
        
        return "未知作者"
    
    def _extract_content(self, soup: BeautifulSoup) -> str:
        """提取内容"""
        # 尝试多种选择器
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
        
        for selector in content_selectors:
            try:
                content_div = soup.select_one(selector)
                if content_div:
                    # 获取文本内容
                    text = content_div.get_text(separator='\n')
                    
                    # 清理文本
                    lines = text.split('\n')
                    cleaned_lines = []
                    
                    for line in lines:
                        line = line.strip()
                        if line and len(line) > 10:  # 过滤短行
                            # 移除广告文本
                            if not any(ad in line for ad in ['请收藏', '求订阅', '广告', '加入书签', '推荐票']):
                                cleaned_lines.append(line)
                    
                    if cleaned_lines:
                        return '\n\n'.join(cleaned_lines)
            except:
                pass
        
        return ""
    
    def _clean_content(self, content: str) -> str:
        """清理内容"""
        # 移除多余空格
        content = re.sub(r'\s+', ' ', content)
        
        # 移除常见干扰文本
        patterns = [
            r'本章未完，请点击下一页继续阅读！',
            r'正在手打中，请稍等片刻，内容更新后，需要重新刷新页面，才能获取最新更新！',
            r'请记住本书首发域名：.*?。.*?',
            r'笔趣阁.*?最快更新！',
            r'记住网址.*?',
            r'【.*?】',
        ]
        
        for pattern in patterns:
            content = re.sub(pattern, '', content)
        
        return content.strip()
    
    def _extract_chapters(self, soup: BeautifulSoup, base_url: str) -> List[Dict]:
        """提取章节列表"""
        chapters = []
        
        # 尝试多种章节列表选择器
        chapter_selectors = [
            'div.chapter-list',
            'ul.chapter-list',
            'div.book-chapter',
            'div#chapter-list',
            'div#list'
        ]
        
        for selector in chapter_selectors:
            try:
                chapter_container = soup.select_one(selector)
                if chapter_container:
                    # 查找所有章节链接
                    chapter_links = chapter_container.find_all('a', href=True)
                    
                    for link in chapter_links[:20]:  # 最多提取20章
                        chapter_title = link.get_text().strip()
                        chapter_url = link['href']
                        
                        # 处理相对链接
                        if not chapter_url.startswith('http'):
                            from urllib.parse import urljoin
                            chapter_url = urljoin(base_url, chapter_url)
                        
                        chapters.append({
                            'title': chapter_title,
                            'url': chapter_url
                        })
                    
                    if chapters:
                        break
            except:
                pass
        
        return chapters
    
    def search_web(self, novel_name: str) -> List[Dict[str, str]]:
        """
        使用百度网页搜索小说
        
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
