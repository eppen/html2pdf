#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
HTML解析调试工具
用于诊断中文文本解析问题
"""

import os
import requests
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import time


def test_html_parsing(html_content=None, url=None):
    """测试HTML解析，检查中文文本是否正确提取"""
    
    if html_content:
        print("=" * 50)
        print("测试HTML内容解析")
        print("=" * 50)
        
        # 测试不同的解析器
        parsers = ['html.parser', 'lxml', 'html5lib']
        
        for parser in parsers:
            try:
                print(f"\n使用解析器: {parser}")
                soup = BeautifulSoup(html_content, parser)
                
                # 查找所有div元素
                divs = soup.find_all('div')
                print(f"找到 {len(divs)} 个div元素")
                
                # 检查文本内容
                for i, div in enumerate(divs[:3]):  # 只显示前3个
                    text = div.get_text(strip=True)
                    if text:
                        print(f"Div {i+1} 文本: {text[:100]}...")
                        print(f"文本长度: {len(text)}")
                        
                        # 检查是否包含中文
                        chinese_chars = [c for c in text if '\u4e00' <= c <= '\u9fff']
                        print(f"中文字符数: {len(chinese_chars)}")
                        
                        if chinese_chars:
                            print(f"中文示例: {''.join(chinese_chars[:10])}")
                        print("-" * 30)
                
            except Exception as e:
                print(f"解析器 {parser} 出错: {str(e)}")
    
    if url:
        print("\n" + "=" * 50)
        print("测试Selenium获取页面内容")
        print("=" * 50)
        
        driver = None
        try:
            # 初始化浏览器
            chrome_options = Options()
            chrome_options.add_argument('--headless')
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument('--disable-gpu')
            
            service = Service(ChromeDriverManager().install())
            driver = webdriver.Chrome(service=service, options=chrome_options)
            
            print(f"访问URL: {url}")
            driver.get(url)
            
            # 等待页面加载
            WebDriverWait(driver, 30).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            time.sleep(3)
            
            # 获取页面源码
            page_source = driver.page_source
            print(f"页面源码长度: {len(page_source)}")
            
            # 解析页面
            soup = BeautifulSoup(page_source, 'html.parser')
            
            # 查找page-container
            page_container = soup.find('div', id='page-container')
            if page_container:
                print("找到page-container")
                
                # 查找页面div
                page_divs = page_container.find_all('div', recursive=False)
                print(f"找到 {len(page_divs)} 个直接子div")
                
                for i, div in enumerate(page_divs[:3]):  # 只检查前3个
                    print(f"\n页面 {i+1}:")
                    print(f"ID: {div.get('id', 'None')}")
                    print(f"Class: {div.get('class', 'None')}")
                    
                    # 获取文本内容
                    text = div.get_text(strip=True)
                    print(f"文本长度: {len(text)}")
                    
                    if text:
                        print(f"文本片段: {text[:200]}...")
                        
                        # 检查中文字符
                        chinese_chars = [c for c in text if '\u4e00' <= c <= '\u9fff']
                        print(f"中文字符数: {len(chinese_chars)}")
                        
                        if chinese_chars:
                            print(f"中文示例: {''.join(chinese_chars[:20])}")
                    else:
                        print("⚠️ 没有找到文本内容！")
                        
                        # 检查是否有嵌套的文本元素
                        nested_texts = []
                        for elem in div.find_all(text=True):
                            clean_text = elem.strip()
                            if clean_text:
                                nested_texts.append(clean_text)
                        
                        if nested_texts:
                            print(f"嵌套文本片段数: {len(nested_texts)}")
                            print(f"嵌套文本示例: {nested_texts[0][:100]}...")
            else:
                print("⚠️ 未找到page-container")
                
                # 尝试查找其他可能的容器
                containers = soup.find_all('div', class_=lambda x: x and 'page' in str(x).lower())
                if containers:
                    print(f"找到 {len(containers)} 个可能的页面容器")
                    for container in containers[:3]:
                        print(f"容器class: {container.get('class')}")
                        print(f"容器id: {container.get('id')}")
            
        except Exception as e:
            print(f"Selenium测试出错: {str(e)}")
        finally:
            if driver:
                driver.quit()


def test_encoding_issues():
    """测试编码问题"""
    print("\n" + "=" * 50)
    print("测试编码问题")
    print("=" * 50)
    
    # 创建包含中文的测试HTML
    test_html = """
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>中文测试页面</title>
    </head>
    <body>
        <div id="page-container">
            <div class="page" id="p1">
                <div class="content">
                    <p>这是一段中文文本。This is English text.</p>
                    <p>包含特殊字符：《》、""''</p>
                    <span class="highlight">高亮文本</span>
                </div>
            </div>
            <div class="page" id="p2">
                <div class="content">
                    <p>第二页的中文内容</p>
                    <p>数字：12345，英文：ABCDE</p>
                </div>
            </div>
        </div>
    </body>
    </html>
    """
    
    # 测试不同编码方式
    encodings = ['utf-8', 'gbk', 'gb2312']
    
    for encoding in encodings:
        try:
            print(f"\n测试编码: {encoding}")
            
            # 将HTML编码为字节串，然后解码
            html_bytes = test_html.encode('utf-8')
            
            try:
                decoded_html = html_bytes.decode(encoding)
                soup = BeautifulSoup(decoded_html, 'html.parser')
                
                # 提取文本
                pages = soup.find_all('div', class_='page')
                for i, page in enumerate(pages):
                    text = page.get_text(strip=True)
                    print(f"页面 {i+1} 文本: {text[:50]}...")
                    
            except UnicodeDecodeError as e:
                print(f"解码失败: {str(e)}")
                
        except Exception as e:
            print(f"编码测试出错: {str(e)}")


def main():
    """主函数"""
    print("HTML解析调试工具")
    print("1. 测试本地HTML文件")
    print("2. 测试在线URL")
    print("3. 测试编码问题")
    
    choice = input("请选择测试类型 (1/2/3): ").strip()
    
    if choice == '1':
        file_path = input("请输入HTML文件路径: ").strip()
        if os.path.exists(file_path):
            with open(file_path, 'r', encoding='utf-8') as f:
                html_content = f.read()
            test_html_parsing(html_content=html_content)
        else:
            print("文件不存在！")
    
    elif choice == '2':
        url = input("请输入URL: ").strip()
        test_html_parsing(url=url)
    
    elif choice == '3':
        test_encoding_issues()
    
    else:
        print("无效选择")


if __name__ == "__main__":
    main()
