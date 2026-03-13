#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
调试百度搜索结果结构
"""

import requests
from bs4 import BeautifulSoup

headers = {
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
}

def debug_baidu_search():
    """调试百度搜索结果结构"""
    print("调试百度搜索结果结构")
    print("============================================================")
    
    # 搜索关键词
    keyword = "三体 小说 在线阅读"
    
    # 发送搜索请求
    url = "https://www.baidu.com/s"
    params = {
        'wd': keyword,
        'rn': '10',
        'ie': 'utf-8',
        'tn': 'baidulocal',
        'oq': '三体'
    }
    
    response = requests.get(url, params=params, headers=headers, timeout=10)
    response.raise_for_status()
    response.encoding = 'utf-8'
    
    # 保存响应内容到文件
    with open('baidu_search_result.html', 'w', encoding='utf-8') as f:
        f.write(response.text)
    
    print(f"搜索请求已发送，响应已保存到 baidu_search_result.html")
    print(f"状态码: {response.status_code}")
    print(f"响应长度: {len(response.text)} 字符")
    
    # 解析HTML
    soup = BeautifulSoup(response.text, 'html.parser')
    
    # 查看所有div标签的class
    print("\n所有div标签的class:")
    divs = soup.find_all('div')
    classes = set()
    for div in divs:
        if div.get('class'):
            classes.add(' '.join(div.get('class')))
    
    for cls in sorted(classes):
        if 'result' in cls.lower():
            print(f"- {cls}")
    
    # 尝试不同的选择器
    print("\n尝试不同的选择器:")
    
    # 方法1: 查找所有带result的class
    result_divs = soup.find_all('div', class_=lambda x: x and 'result' in x.lower())
    print(f"方法1 - 找到 {len(result_divs)} 个结果")
    
    # 方法2: 查找所有带t的class（百度常用）
    t_divs = soup.find_all('div', class_=lambda x: x and 't' in x)
    print(f"方法2 - 找到 {len(t_divs)} 个结果")
    
    # 方法3: 查找所有带c-container的class
    c_container_divs = soup.find_all('div', class_='c-container')
    print(f"方法3 - 找到 {len(c_container_divs)} 个结果")
    
    # 检查前几个结果
    print("\n前3个结果的结构:")
    for i, div in enumerate(c_container_divs[:3], 1):
        print(f"\n结果 {i}:")
        print(f"class: {div.get('class')}")
        
        # 查找标题
        title_elem = div.find('h3')
        if title_elem:
            title_link = title_elem.find('a')
            if title_link:
                print(f"标题: {title_link.get_text().strip()}")
                print(f"链接: {title_link.get('href')}")
        
        # 查找摘要
        abstract_elem = div.find('div', class_=lambda x: x and ('abstract' in x.lower() or 'c-abstract' in x.lower()))
        if abstract_elem:
            print(f"摘要: {abstract_elem.get_text().strip()[:100]}...")

if __name__ == "__main__":
    debug_baidu_search()
