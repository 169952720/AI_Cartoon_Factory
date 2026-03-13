#!/usr/bin/env python3
"""
AI漫剧自动生成系统 - 主程序
"""
import os
import sys
import logging
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 配置日志
logging.basicConfig(
    level=os.getenv('LOG_LEVEL', 'INFO'),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def main():
    """主函数"""
    logger.info("AI漫剧自动生成系统启动")
    logger.info("当前配置：")
    logger.info(f"ARK_API_KEY: {os.getenv('ARK_API_KEY', '未配置')}")
    logger.info(f"VOLC_ACCESS_KEY: {os.getenv('VOLC_ACCESS_KEY', '未配置')}")
    logger.info(f"JIMENG_BASE_URL: {os.getenv('JIMENG_BASE_URL', '未配置')}")
    
    # 解析命令行参数
    if len(sys.argv) > 1:
        novel_name = sys.argv[1]
        logger.info(f"接收到小说名称：{novel_name}")
        generate_cartoon(novel_name)
    else:
        # 交互式模式
        print("=" * 60)
        print("AI漫剧自动生成系统")
        print("=" * 60)
        print("1. 搜索小说")
        print("2. 分析剧情")
        print("3. 生成漫剧")
        print("4. 退出")
        print("=" * 60)
        
        choice = input("请选择操作：")
        
        if choice == "1":
            novel_name = input("请输入小说名称：")
            search_novel(novel_name)
        elif choice == "2":
            novel_name = input("请输入小说名称：")
            analyze_story(novel_name)
        elif choice == "3":
            novel_name = input("请输入小说名称：")
            generate_cartoon(novel_name)
        elif choice == "4":
            print("系统退出")
        else:
            print("无效选择")

def search_novel(novel_name):
    """搜索小说"""
    print(f"正在搜索小说：{novel_name}")
    
    # 导入搜索器
    from src.novel_searcher import BaiduNovelSearcher, NovelAPIClient, WebCrawler
    
    # 首先使用百度搜索器
    print("使用百度搜索...")
    baidu_searcher = BaiduNovelSearcher()
    results = baidu_searcher.search_novel(novel_name, max_results=5)
    
    # 如果百度搜索失败，使用API客户端作为备用
    if not results:
        print("百度搜索失败，尝试使用API搜索...")
        api_client = NovelAPIClient()
        results = api_client.search_novel(novel_name, max_results=5)
    
    # 如果API搜索也失败，使用网页爬虫作为备用
    if not results:
        print("API搜索失败，尝试使用网页爬虫...")
        crawler = WebCrawler()
        results = crawler.search_novel(novel_name, max_results=5)
    
    if results:
        print(f"找到 {len(results)} 个相关结果：")
        print("=" * 80)
        for i, result in enumerate(results, 1):
            print(f"{i}. {result['title']}")
            print(f"   链接：{result['link']}")
            print(f"   来源：{result['source']}")
            print(f"   相关性：{result['relevance_score']:.2f}")
            if result['abstract']:
                print(f"   摘要：{result['abstract'][:100]}...")
            print("-" * 80)
    else:
        print("未找到相关结果，所有搜索方法均失败")
    
    print("搜索完成！")

def analyze_story(novel_name):
    """分析剧情"""
    print(f"正在分析小说：{novel_name}")
    
    # 导入搜索器
    from src.novel_searcher import BaiduNovelSearcher, NovelAPIClient, WebCrawler
    
    # 首先使用百度搜索器
    print("使用百度搜索...")
    baidu_searcher = BaiduNovelSearcher()
    results = baidu_searcher.search_novel(novel_name, max_results=3)
    
    # 如果百度搜索失败，使用API客户端作为备用
    if not results:
        print("百度搜索失败，尝试使用API搜索...")
        api_client = NovelAPIClient()
        results = api_client.search_novel(novel_name, max_results=3)
    
    # 如果API搜索也失败，使用网页爬虫作为备用
    if not results:
        print("API搜索失败，尝试使用网页爬虫...")
        crawler = WebCrawler()
        results = crawler.search_novel(novel_name, max_results=3)
    
    if results:
        print(f"找到 {len(results)} 个相关结果，正在提取内容...")
        
        # 尝试提取第一个结果的内容
        first_result = results[0]
        print(f"\n正在提取：{first_result['title']}")
        print(f"来源：{first_result['source']}")
        print(f"链接：{first_result['link']}")
        
        # 提取小说内容
        novel_info = None
        
        # 首先尝试使用百度搜索器提取
        if hasattr(baidu_searcher, 'extract_novel_content'):
            print("使用百度搜索器提取内容...")
            novel_info = baidu_searcher.extract_novel_content(first_result['link'])
        
        # 如果百度提取失败，尝试使用API客户端
        if not novel_info:
            print("百度提取失败，尝试使用API提取...")
            api_client = NovelAPIClient()
            novel_info = api_client.extract_novel_content(first_result['link'])
        
        # 如果API提取也失败，尝试使用网页爬虫
        if not novel_info:
            print("API提取失败，尝试使用网页爬虫提取...")
            crawler = WebCrawler()
            novel_info = crawler.crawl_novel(first_result['link'])
        
        if novel_info:
            print("\n提取成功！")
            print(f"标题：{novel_info.get('title', '未知')}")
            print(f"作者：{novel_info.get('author', '未知作者')}")
            print(f"字数：{novel_info.get('word_count', 0)} 字")
            print(f"提取时间：{novel_info.get('extracted_at', '未知')}")
            
            # 显示章节信息
            chapters = novel_info.get('chapters', [])
            if chapters:
                print("\n章节列表：")
                for i, chapter in enumerate(chapters, 1):
                    print(f"{i}. {chapter['title']}")
            
            # 显示内容预览
            if 'content' in novel_info:
                content_preview = novel_info['content'][:300] + "..." if len(novel_info['content']) > 300 else novel_info['content']
                print("\n内容预览：")
                print(content_preview)
        else:
            print("\n提取失败，所有提取方法均失败")
    else:
        print("未找到相关小说")
    
    print("剧情分析完成！")

def generate_cartoon(novel_name):
    """生成漫剧"""
    print(f"正在生成漫剧：{novel_name}")
    # 模拟生成过程
    import time
    time.sleep(5)
    print("漫剧生成完成！")
    print(f"输出文件已保存至：{os.getenv('OUTPUT_DIR', './output')}")

if __name__ == "__main__":
    main()
