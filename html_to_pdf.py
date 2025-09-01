#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
HTML转PDF工具
支持从URL读取HTML内容并转换为PDF文件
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
from playwright.sync_api import sync_playwright
import PyPDF2
import time


class HTMLToPDFConverter:
    """HTML转PDF转换器类"""
    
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
            
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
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
        """使用Playwright获取HTML内容"""
        try:
            print(f"正在使用浏览器获取页面内容: {url}")
            
            with sync_playwright() as p:
                # 启动浏览器
                browser = p.chromium.launch(headless=True)
                page = browser.new_page()
                
                # 设置用户代理
                page.set_extra_http_headers({
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
                })
                
                # 导航到页面
                page.goto(url, wait_until='networkidle', timeout=30000)
                
                # 等待页面完全加载
                page.wait_for_timeout(2000)
                
                # 获取页面内容
                html_content = page.content()
                
                # 关闭浏览器
                browser.close()
                
                return html_content
                
        except Exception as e:
            # 如果Playwright失败，回退到requests
            print(f"浏览器获取失败，尝试使用requests: {str(e)}")
            try:
                response = self.session.get(url, timeout=30)
                response.raise_for_status()
                response.encoding = response.apparent_encoding
                return response.text
            except requests.exceptions.RequestException as req_e:
                raise Exception(f"获取页面失败: {str(req_e)}")
    
    def fetch_html_with_pagination(self, url, max_pages=10):
        """获取支持分页的网页内容"""
        try:
            print(f"正在获取多页内容: {url}")
            
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                page = browser.new_page()
                
                page.set_extra_http_headers({
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                })
                
                page.goto(url, wait_until='networkidle', timeout=30000)
                page.wait_for_timeout(2000)
                
                pages_content = []
                current_page = 1
                
                while current_page <= max_pages:
                    print(f"正在获取第 {current_page} 页内容...")
                    
                    # 获取当前页面内容
                    html_content = page.content()
                    pages_content.append({
                        'page_number': current_page,
                        'content': html_content,
                        'url': page.url
                    })
                    
                    # 查找下一页按钮
                    next_button = None
                    next_selectors = [
                        'a[rel="next"]',
                        'a:has-text("下一页")',
                        'a:has-text("Next")',
                        'a:has-text(">")',
                        '.next',
                        '.pagination-next',
                        '[aria-label*="next" i]'
                    ]
                    
                    for selector in next_selectors:
                        try:
                            next_button = page.locator(selector).first
                            if next_button.is_visible():
                                break
                        except:
                            continue
                    
                    # 如果找到下一页按钮，点击它
                    if next_button and next_button.is_visible():
                        try:
                            next_button.click()
                            page.wait_for_load_state('networkidle')
                            page.wait_for_timeout(2000)
                            current_page += 1
                        except:
                            print("无法点击下一页按钮，停止分页获取")
                            break
                    else:
                        print("未找到下一页按钮，完成获取")
                        break
                
                browser.close()
                return pages_content
                
        except Exception as e:
            raise Exception(f"获取分页内容失败: {str(e)}")
    
    def generate_filename(self, url):
        """根据URL生成PDF文件名"""
        parsed = urlparse(url)
        domain = parsed.netloc.replace('www.', '')
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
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
            
            merger = PyPDF2.PdfMerger()
            
            for pdf_file in pdf_files:
                if os.path.exists(pdf_file):
                    print(f"添加PDF文件: {os.path.basename(pdf_file)}")
                    merger.append(pdf_file)
            
            # 写入合并后的PDF
            with open(output_path, 'wb') as output_file:
                merger.write(output_file)
            
            merger.close()
            
            # 删除临时PDF文件
            for pdf_file in pdf_files:
                try:
                    os.remove(pdf_file)
                    print(f"删除临时文件: {os.path.basename(pdf_file)}")
                except:
                    pass
            
            return True
            
        except Exception as e:
            raise Exception(f"PDF合并失败: {str(e)}")
    
    def process_pages_to_pdf(self, pages_content, output_dir="./pdfs", custom_filename=None):
        """处理多页内容并生成合并的PDF"""
        if not pages_content:
            raise ValueError("没有页面内容可处理")
        
        # 创建输出目录
        os.makedirs(output_dir, exist_ok=True)
        
        # 生成文件名
        if custom_filename:
            final_filename = custom_filename if custom_filename.endswith('.pdf') else f"{custom_filename}.pdf"
        else:
            first_page_url = pages_content[0]['url']
            final_filename = self.generate_filename(first_page_url)
        
        final_output_path = os.path.join(output_dir, final_filename)
        
        # 如果只有一页，直接转换
        if len(pages_content) == 1:
            print("只有一页内容，直接转换...")
            self.convert_to_pdf(pages_content[0]['content'], final_output_path)
            return final_output_path
        
        # 多页处理：逐页转换后合并
        temp_pdf_files = []
        temp_dir = os.path.join(output_dir, "temp")
        os.makedirs(temp_dir, exist_ok=True)
        
        try:
            for i, page_data in enumerate(pages_content, 1):
                temp_filename = f"page_{i:03d}.pdf"
                temp_path = os.path.join(temp_dir, temp_filename)
                
                print(f"转换第 {i} 页为PDF...")
                self.convert_to_pdf(page_data['content'], temp_path)
                temp_pdf_files.append(temp_path)
            
            # 合并所有PDF
            print("开始合并PDF文件...")
            self.merge_pdfs(temp_pdf_files, final_output_path)
            
            # 清理临时目录
            try:
                os.rmdir(temp_dir)
            except:
                pass
            
            return final_output_path
            
        except Exception as e:
            # 清理临时文件
            for temp_file in temp_pdf_files:
                try:
                    os.remove(temp_file)
                except:
                    pass
            raise e
    
    def process_url(self, url, output_dir="./pdfs", custom_filename=None, enable_pagination=False, max_pages=10):
        """处理URL转PDF的完整流程"""
        # 验证URL
        if not self.validate_url(url):
            raise ValueError("无效的URL格式")
        
        # 创建输出目录
        os.makedirs(output_dir, exist_ok=True)
        
        if enable_pagination:
            # 获取分页内容
            pages_content = self.fetch_html_with_pagination(url, max_pages)
            
            if not pages_content:
                raise Exception("未获取到任何页面内容")
            
            print(f"共获取到 {len(pages_content)} 页内容")
            
            # 处理多页内容
            output_path = self.process_pages_to_pdf(pages_content, output_dir, custom_filename)
        else:
            # 单页处理（原有逻辑）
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


def main():
    """主函数"""
    print("=" * 50)
    print("HTML转PDF工具")
    print("=" * 50)
    
    converter = HTMLToPDFConverter()
    
    while True:
        try:
            # 获取用户输入
            print("\n请输入要转换的网页URL (输入 'quit' 退出):")
            url = input("URL: ").strip()
            
            if url.lower() in ['quit', 'exit', 'q']:
                print("感谢使用，再见！")
                break
            
            if not url:
                print("URL不能为空，请重新输入。")
                continue
            
            # 询问是否启用分页处理
            print("\n是否启用分页处理？(y/n) - 自动检测并处理多页内容:")
            enable_pagination = input("分页处理: ").strip().lower() in ['y', 'yes', '是']
            
            max_pages = 10
            if enable_pagination:
                print("\n请输入最大页数限制 (直接回车使用默认值 10):")
                max_pages_input = input("最大页数: ").strip()
                if max_pages_input.isdigit():
                    max_pages = int(max_pages_input)
            
            # 询问输出目录
            print("\n请输入PDF保存目录 (直接回车使用默认目录 './pdfs'):")
            output_dir = input("目录: ").strip()
            if not output_dir:
                output_dir = "./pdfs"
            
            # 询问自定义文件名
            print("\n请输入PDF文件名 (直接回车使用自动生成的文件名):")
            custom_filename = input("文件名: ").strip()
            
            # 执行转换
            print(f"\n开始处理URL: {url}")
            if enable_pagination:
                print(f"启用分页处理，最大页数: {max_pages}")
            
            output_path = converter.process_url(
                url=url,
                output_dir=output_dir,
                custom_filename=custom_filename if custom_filename else None,
                enable_pagination=enable_pagination,
                max_pages=max_pages
            )
            
            print(f"✅ 转换成功！")
            print(f"📁 PDF文件保存位置: {os.path.abspath(output_path)}")
            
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


if __name__ == "__main__":
    main()
