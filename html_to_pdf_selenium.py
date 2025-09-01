#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
HTML转PDF工具 - 使用Selenium浏览器自动化
支持从URL读取HTML内容并转换为PDF文件，支持分页和PDF合并
"""

import os
import sys
import requests
from urllib.parse import urlparse
import pdfkit
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import PyPDF2
import time


class HTMLToPDFConverter:
    """HTML转PDF转换器类 - 使用Selenium"""
    
    def __init__(self):
        """初始化转换器"""
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        self.driver = None
        self.use_selenium = False
        
    def init_selenium(self, headless=True):
        """初始化Selenium浏览器"""
        try:
            chrome_options = Options()
            if headless:
                chrome_options.add_argument('--headless')
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument('--disable-gpu')
            chrome_options.add_argument('--window-size=1920,1080')
            chrome_options.add_argument('--disable-blink-features=AutomationControlled')
            chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
            chrome_options.add_experimental_option('useAutomationExtension', False)
            
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            
            # 执行脚本来隐藏webdriver属性
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            
            self.use_selenium = True
            print("✅ Selenium浏览器初始化成功")
            return True
        except Exception as e:
            print(f"⚠️ Selenium初始化失败: {str(e)}")
            print("将使用requests方式获取页面内容")
            self.use_selenium = False
            return False
    
    def close_selenium(self):
        """关闭Selenium浏览器"""
        if self.driver:
            self.driver.quit()
            self.driver = None
            self.use_selenium = False
        
    def validate_url(self, url):
        """验证URL是否有效"""
        try:
            result = urlparse(url)
            return all([result.scheme, result.netloc])
        except:
            return False
    
    def fetch_html(self, url):
        """从URL获取HTML内容"""
        if self.use_selenium and self.driver:
            return self.fetch_html_selenium(url)
        else:
            return self.fetch_html_requests(url)
    
    def fetch_html_selenium(self, url):
        """使用Selenium获取HTML内容"""
        try:
            print(f"正在使用浏览器获取页面内容: {url}")
            self.driver.get(url)
            
            # 等待页面加载完成
            WebDriverWait(self.driver, 15).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            
            # 额外等待JavaScript渲染
            time.sleep(3)
            
            # 滚动到页面底部以触发懒加载
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(2)
            self.driver.execute_script("window.scrollTo(0, 0);")
            
            # 获取页面HTML
            html_content = self.driver.page_source
            print(f"✅ 成功获取页面内容，长度: {len(html_content)} 字符")
            return html_content
            
        except Exception as e:
            raise Exception(f"使用浏览器获取页面失败: {str(e)}")
    
    def fetch_html_requests(self, url):
        """使用requests获取HTML内容"""
        try:
            print(f"正在获取页面内容: {url}")
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            response.encoding = response.apparent_encoding
            return response.text
        except requests.exceptions.RequestException as e:
            raise Exception(f"获取页面失败: {str(e)}")
    
    def fetch_html_with_pagination(self, url, max_pages=5):
        """获取支持分页的HTML内容"""
        if not self.use_selenium or not self.driver:
            raise Exception("分页功能需要启用Selenium浏览器")
        
        all_content = []
        
        try:
            print(f"正在获取多页内容: {url}")
            self.driver.get(url)
            
            # 等待页面加载
            WebDriverWait(self.driver, 15).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            
            for page_num in range(1, max_pages + 1):
                print(f"正在获取第 {page_num} 页内容...")
                
                # 等待页面完全加载
                time.sleep(2)
                
                # 滚动页面以确保内容加载
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(1)
                self.driver.execute_script("window.scrollTo(0, 0);")
                
                # 获取当前页面内容
                html_content = self.driver.page_source
                current_url = self.driver.current_url
                
                all_content.append({
                    'page': page_num,
                    'url': current_url,
                    'content': html_content
                })
                
                # 尝试查找并点击下一页按钮
                next_button = None
                next_selectors = [
                    "//a[contains(text(), '下一页')]",
                    "//a[contains(text(), 'Next')]",
                    "//a[contains(text(), '>')]]",
                    "//button[contains(text(), '下一页')]",
                    "//button[contains(text(), 'Next')]",
                    "//a[@aria-label='Next']",
                    "//a[@title='Next']",
                    "//a[contains(@class, 'next')]",
                    "//button[contains(@class, 'next')]"
                ]
                
                found_next = False
                for selector in next_selectors:
                    try:
                        elements = self.driver.find_elements(By.XPATH, selector)
                        for element in elements:
                            if element.is_displayed() and element.is_enabled():
                                print(f"找到下一页按钮: {selector}")
                                element.click()
                                
                                # 等待页面跳转
                                time.sleep(3)
                                
                                # 检查URL是否改变
                                new_url = self.driver.current_url
                                if new_url != current_url:
                                    found_next = True
                                    break
                                
                    except Exception as e:
                        continue
                    
                    if found_next:
                        break
                
                if not found_next:
                    print(f"未找到下一页按钮或无法继续，共获取 {page_num} 页")
                    break
            
            print(f"✅ 成功获取 {len(all_content)} 页内容")
            return all_content
            
        except Exception as e:
            raise Exception(f"分页获取失败: {str(e)}")
    
    def generate_filename(self, url, page_num=None):
        """根据URL生成PDF文件名"""
        parsed = urlparse(url)
        domain = parsed.netloc.replace('www.', '')
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        if page_num is not None:
            filename = f"{domain}_page{page_num}_{timestamp}.pdf"
        else:
            filename = f"{domain}_{timestamp}.pdf"
            
        # 清理文件名中的非法字符
        invalid_chars = '<>:"/\\|?*'
        for char in invalid_chars:
            filename = filename.replace(char, '_')
        return filename
    
    def convert_to_pdf(self, html_content, output_path, options=None):
        """将HTML内容转换为PDF"""
        try:
            # 默认PDF配置选项
            default_options = {
                'page-size': 'A4',
                'margin-top': '0.75in',
                'margin-right': '0.75in',
                'margin-bottom': '0.75in',
                'margin-left': '0.75in',
                'encoding': "UTF-8",
                'no-outline': None,
                'enable-local-file-access': None,
                'load-error-handling': 'ignore',
                'load-media-error-handling': 'ignore'
            }
            
            if options:
                default_options.update(options)
            
            print(f"正在转换为PDF: {output_path}")
            pdfkit.from_string(html_content, output_path, options=default_options)
            return True
            
        except Exception as e:
            raise Exception(f"PDF转换失败: {str(e)}")
    
    def merge_pdfs(self, pdf_files, output_path):
        """合并多个PDF文件"""
        try:
            print(f"正在合并 {len(pdf_files)} 个PDF文件...")
            
            pdf_merger = PyPDF2.PdfMerger()
            
            for pdf_file in pdf_files:
                if os.path.exists(pdf_file):
                    pdf_merger.append(pdf_file)
                    print(f"  添加: {os.path.basename(pdf_file)}")
                else:
                    print(f"  ⚠️ 文件不存在: {pdf_file}")
            
            pdf_merger.write(output_path)
            pdf_merger.close()
            
            print(f"✅ PDF合并完成: {output_path}")
            return True
            
        except Exception as e:
            raise Exception(f"PDF合并失败: {str(e)}")
    
    def process_url(self, url, output_dir="./pdfs", custom_filename=None, use_pagination=False, max_pages=5):
        """处理URL转PDF的完整流程"""
        # 验证URL
        if not self.validate_url(url):
            raise ValueError("无效的URL格式")
        
        # 创建输出目录
        os.makedirs(output_dir, exist_ok=True)
        
        if use_pagination:
            return self.process_url_with_pagination(url, output_dir, custom_filename, max_pages)
        else:
            return self.process_single_url(url, output_dir, custom_filename)
    
    def process_single_url(self, url, output_dir, custom_filename):
        """处理单个URL"""
        # 获取HTML内容
        html_content = self.fetch_html(url)
        
        # 生成文件名
        if custom_filename:
            filename = custom_filename if custom_filename.endswith('.pdf') else f"{custom_filename}.pdf"
        else:
            filename = self.generate_filename(url)
        
        output_path = os.path.join(output_dir, filename)
        
        # 转换为PDF
        self.convert_to_pdf(html_content, output_path)
        
        return output_path
    
    def process_url_with_pagination(self, url, output_dir, custom_filename, max_pages):
        """处理带分页的URL"""
        # 获取所有页面内容
        pages_content = self.fetch_html_with_pagination(url, max_pages)
        
        if not pages_content:
            raise Exception("未能获取任何页面内容")
        
        pdf_files = []
        base_filename = custom_filename or urlparse(url).netloc.replace('www.', '')
        
        # 为每一页生成PDF
        for page_data in pages_content:
            page_num = page_data['page']
            content = page_data['content']
            
            filename = f"{base_filename}_page{page_num}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
            filename = filename.replace('<>:"/\\|?*', '_')  # 清理非法字符
            
            output_path = os.path.join(output_dir, filename)
            
            try:
                self.convert_to_pdf(content, output_path)
                pdf_files.append(output_path)
                print(f"✅ 第 {page_num} 页转换完成")
            except Exception as e:
                print(f"⚠️ 第 {page_num} 页转换失败: {str(e)}")
        
        if not pdf_files:
            raise Exception("没有成功转换任何页面")
        
        # 合并所有PDF
        merged_filename = f"{base_filename}_merged_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        merged_path = os.path.join(output_dir, merged_filename)
        
        self.merge_pdfs(pdf_files, merged_path)
        
        return {
            'merged_pdf': merged_path,
            'individual_pdfs': pdf_files,
            'total_pages': len(pdf_files)
        }


def main():
    """主函数"""
    print("=" * 60)
    print("HTML转PDF工具 (支持Selenium浏览器自动化)")
    print("=" * 60)
    
    converter = HTMLToPDFConverter()
    
    # 询问是否使用浏览器模式
    print("\n选择获取页面内容的方式:")
    print("1. 使用浏览器自动化 (推荐，支持JavaScript渲染)")
    print("2. 使用简单HTTP请求 (快速，但可能无法获取动态内容)")
    
    while True:
        choice = input("请选择 (1/2): ").strip()
        if choice == '1':
            if not converter.init_selenium(headless=True):
                print("浏览器初始化失败，将使用HTTP请求模式")
            break
        elif choice == '2':
            print("使用HTTP请求模式")
            break
        else:
            print("请输入 1 或 2")
    
    try:
        while True:
            try:
                # 获取用户输入
                print("\n" + "="*50)
                print("请输入要转换的网页URL (输入 'quit' 退出):")
                url = input("URL: ").strip()
                
                if url.lower() in ['quit', 'exit', 'q']:
                    print("感谢使用，再见！")
                    break
                
                if not url:
                    print("URL不能为空，请重新输入。")
                    continue
                
                # 询问是否使用分页功能
                if converter.use_selenium:
                    print("\n是否启用分页功能？")
                    print("如果网站有多页内容，程序会自动查找'下一页'按钮并获取所有页面")
                    use_pagination = input("启用分页 (y/n, 默认: n): ").strip().lower() in ['y', 'yes', '是']
                    
                    max_pages = 5
                    if use_pagination:
                        try:
                            max_pages = int(input("最大页数 (默认: 5): ").strip() or "5")
                        except ValueError:
                            max_pages = 5
                else:
                    use_pagination = False
                    max_pages = 1
                
                # 询问输出目录
                print("\n请输入PDF保存目录 (直接回车使用默认目录 './pdfs'):")
                output_dir = input("目录: ").strip()
                if not output_dir:
                    output_dir = "./pdfs"
                
                # 询问自定义文件名
                print("\n请输入PDF文件名前缀 (直接回车使用自动生成的文件名):")
                custom_filename = input("文件名前缀: ").strip()
                
                # 执行转换
                print(f"\n开始处理URL: {url}")
                if use_pagination:
                    print(f"分页模式，最大页数: {max_pages}")
                
                result = converter.process_url(
                    url=url,
                    output_dir=output_dir,
                    custom_filename=custom_filename if custom_filename else None,
                    use_pagination=use_pagination,
                    max_pages=max_pages
                )
                
                if isinstance(result, dict):
                    # 分页模式结果
                    print(f"✅ 分页转换成功！")
                    print(f"📄 总页数: {result['total_pages']}")
                    print(f"📁 合并PDF: {os.path.abspath(result['merged_pdf'])}")
                    print(f"📁 单页PDF数量: {len(result['individual_pdfs'])}")
                else:
                    # 单页模式结果
                    print(f"✅ 转换成功！")
                    print(f"📁 PDF文件保存位置: {os.path.abspath(result)}")
                
                # 询问是否继续
                print("\n是否继续转换其他页面？(y/n)")
                continue_choice = input().strip().lower()
                if continue_choice not in ['y', 'yes', '是']:
                    print("感谢使用，再见！")
                    break
                    
            except KeyboardInterrupt:
                print("\n\n用户中断操作，退出程序。")
                break
            except Exception as e:
                print(f"❌ 错误: {str(e)}")
                print("请检查URL是否正确，或稍后重试。\n")
    
    finally:
        # 确保关闭浏览器
        converter.close_selenium()


if __name__ == "__main__":
    main()
