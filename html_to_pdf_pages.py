#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
HTML分页转PDF工具 - 处理page-container结构的网页
每个页面div单独转换为PDF，最后合并
"""

import os
import time
import requests
from datetime import datetime
from urllib.parse import urlparse
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
import pdfkit
from PyPDF2 import PdfMerger, PdfReader, PdfWriter
import re


class PagedHTMLToPDFConverter:
    """分页HTML转PDF转换器"""
    
    def __init__(self):
        """初始化转换器"""
        self.driver = None
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        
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
            chrome_options.add_argument('--disable-web-security')
            chrome_options.add_argument('--allow-running-insecure-content')
            
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            print("✅ Selenium浏览器初始化成功")
            return True
        except Exception as e:
            print(f"❌ Selenium初始化失败: {str(e)}")
            return False
    
    def close_selenium(self):
        """关闭Selenium浏览器"""
        if self.driver:
            self.driver.quit()
            self.driver = None
    
    def validate_url(self, url):
        """验证URL是否有效"""
        try:
            result = urlparse(url)
            # 支持http, https, file协议
            valid_schemes = ['http', 'https', 'file']
            if result.scheme in valid_schemes:
                if result.scheme == 'file':
                    return True  # file协议不需要netloc
                else:
                    return bool(result.netloc)  # http/https需要netloc
            return False
        except:
            return False
    
    def get_page_content(self, url):
        """使用Selenium获取完整页面内容"""
        try:
            print(f"正在获取页面内容: {url}")
            
            if not self.driver:
                if not self.init_selenium():
                    raise Exception("无法初始化浏览器")
            
            # 访问页面
            self.driver.get(url)
            
            # 等待页面加载完成
            WebDriverWait(self.driver, 30).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            
            # 额外等待确保动态内容加载
            time.sleep(3)
            
            # 获取页面HTML
            page_source = self.driver.page_source
            
            return page_source
            
        except Exception as e:
            raise Exception(f"获取页面失败: {str(e)}")
    
    def extract_pages_from_html(self, html_content, base_url):
        """从HTML中提取各个页面div，保持服务器端资源路径"""
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # 查找page-container
            page_container = soup.find('div', id='page-container')
            if not page_container:
                # 如果没有找到page-container，尝试查找其他可能的容器
                page_container = soup.find('div', class_=lambda x: x and 'page' in x.lower())
                if not page_container:
                    raise Exception("未找到page-container或类似的页面容器")
            
            print(f"找到页面容器: {page_container.get('id', page_container.get('class', 'unknown'))}")
            
            # 查找所有页面div
            page_divs = []
            
            # 方法1: 查找有data-page-no属性的div
            divs_with_page_no = page_container.find_all('div', attrs={'data-page-no': True})
            if divs_with_page_no:
                page_divs = divs_with_page_no
                print(f"通过data-page-no找到 {len(page_divs)} 个页面")
            else:
                # 方法2: 查找id为p1, p2, p3...的div
                p_divs = page_container.find_all('div', id=re.compile(r'^p\d+$'))
                if p_divs:
                    page_divs = p_divs
                    print(f"通过id模式(p1,p2,p3...)找到 {len(page_divs)} 个页面")
                else:
                    # 方法3: 查找有特定class的div
                    class_divs = page_container.find_all('div', class_=re.compile(r'.*page.*|.*pf.*'))
                    if class_divs:
                        page_divs = class_divs
                        print(f"通过class模式找到 {len(page_divs)} 个页面")
                    else:
                        # 方法4: 获取容器下所有直接子div
                        direct_divs = page_container.find_all('div', recursive=False)
                        if direct_divs:
                            page_divs = direct_divs
                            print(f"获取所有直接子div: {len(page_divs)} 个")
            
            if not page_divs:
                raise Exception("未找到任何页面div")
            
            pages = []
            for i, page_div in enumerate(page_divs, 1):
                page_id = page_div.get('id', f'page_{i}')
                pages.append({
                    'id': page_id,
                    'number': i,
                    'div_element': page_div,  # 保存原始div元素
                    'base_url': base_url     # 保存基础URL
                })
                print(f"提取页面 {i}: {page_id}")
            
            return pages, soup  # 返回页面列表和完整的soup对象
            
        except Exception as e:
            raise Exception(f"提取页面失败: {str(e)}")
    
    def create_page_focused_html(self, original_soup, target_page_div, base_url):
        """创建只显示特定页面的完整HTML，保持所有资源路径"""
        try:
            # 创建原始HTML的副本
            soup_copy = BeautifulSoup(str(original_soup), 'html.parser')
            
            # 添加base标签以确保资源路径正确
            head = soup_copy.find('head')
            if head:
                # 移除可能存在的base标签
                existing_base = head.find('base')
                if existing_base:
                    existing_base.decompose()
                
                # 添加新的base标签
                base_tag = soup_copy.new_tag('base', href=base_url)
                head.insert(0, base_tag)
            
            # 查找page-container
            page_container = soup_copy.find('div', id='page-container')
            if not page_container:
                page_container = soup_copy.find('div', class_=lambda x: x and 'page' in x.lower())
            
            if page_container:
                # 获取目标页面的ID
                target_page_id = target_page_div.get('id')
                
                # 找到并保留目标页面，隐藏其他页面
                all_page_divs = page_container.find_all('div', recursive=False)
                
                for div in all_page_divs:
                    if div.get('id') != target_page_id:
                        # 隐藏其他页面
                        div['style'] = 'display: none;'
                    else:
                        # 为当前页面的div的第一个子div添加opened类
                        first_child_div = div.find('div')
                        if first_child_div:
                            current_classes = first_child_div.get('class', [])
                            if isinstance(current_classes, str):
                                current_classes = current_classes.split()
                            if 'opened' not in current_classes:
                                current_classes.append('opened')
                                first_child_div['class'] = current_classes
                
                # 添加样式确保只显示目标页面
                style_content = f"""
                <style>
                    /* 隐藏除目标页面外的所有页面 */
                    #page-container > div {{
                        display: none !important;
                    }}
                    #page-container > div#{target_page_id} {{
                        display: block !important;
                    }}
                    /* 确保页面正确显示 */
                    body {{
                        margin: 0;
                        padding: 0;
                    }}
                    #{target_page_id} {{
                        margin: 0;
                        padding: 20px;
                    }}
                </style>
                """
                
                # 添加样式到head
                head = soup_copy.find('head')
                if head:
                    style_tag = BeautifulSoup(style_content, 'html.parser')
                    head.append(style_tag)
            
            return str(soup_copy)
            
        except Exception as e:
            raise Exception(f"创建页面HTML失败: {str(e)}")
    
    def create_standalone_page_html(self, head_content, page_div_html):
        """创建独立的页面HTML（已废弃，保留为兼容性）"""
        html_template = f"""<!DOCTYPE html>
<html>
{head_content}
<body>
    <div style="margin: 0; padding: 20px;">
        {page_div_html}
    </div>
</body>
</html>"""
        return html_template
    
    def convert_page_to_pdf(self, page_html, output_path):
        """将单个页面HTML转换为PDF"""
        try:
            options = {
                'page-size': 'A4',
                'margin-top': '0.2in',
                'margin-right': '0.3in', 
                'margin-bottom': '0.3in',
                'margin-left': '0.2in',
                'encoding': "UTF-8",
                'no-outline': None,
                'enable-local-file-access': None,
                'load-error-handling': 'ignore',
                'load-media-error-handling': 'ignore',
                'disable-smart-shrinking': None,
                'print-media-type': None
            }
            
            pdfkit.from_string(page_html, output_path, options=options)
            
            # 检查生成的PDF页数，如果大于1页则只保留第一页
            self._ensure_single_page_pdf(output_path)
            
            return True
            
        except Exception as e:
            raise Exception(f"PDF转换失败: {str(e)}")
    
    def _ensure_single_page_pdf(self, pdf_path):
        """确保PDF只有一页，如果有多页则只保留第一页"""
        try:
            from PyPDF2 import PdfReader, PdfWriter
            
            # 读取PDF文件
            reader = PdfReader(pdf_path)
            page_count = len(reader.pages)
            
            if page_count > 1:
                print(f"⚠️ 检测到PDF有{page_count}页，将只保留第一页")
                
                # 创建新的PDF写入器，只包含第一页
                writer = PdfWriter()
                writer.add_page(reader.pages[0])
                
                # 重写文件
                with open(pdf_path, 'wb') as output_file:
                    writer.write(output_file)
                
                print(f"✅ 已将PDF裁剪为单页")
            
        except Exception as e:
            print(f"⚠️ 检查PDF页数时出错: {str(e)}")
            # 不抛出异常，因为这不是关键错误
    
    def merge_pdfs(self, pdf_files, output_path):
        """合并多个PDF文件"""
        try:
            print(f"正在合并 {len(pdf_files)} 个PDF文件...")
            
            merger = PdfMerger()
            
            for pdf_file in pdf_files:
                if os.path.exists(pdf_file):
                    merger.append(pdf_file)
                    print(f"添加: {os.path.basename(pdf_file)}")
                else:
                    print(f"⚠️ 文件不存在: {pdf_file}")
            
            with open(output_path, 'wb') as output_file:
                merger.write(output_file)
            
            merger.close()
            print(f"✅ PDF合并完成: {output_path}")
            return True
            
        except Exception as e:
            raise Exception(f"PDF合并失败: {str(e)}")
    
    def cleanup_temp_files(self, temp_files):
        """清理临时文件"""
        for file_path in temp_files:
            try:
                if os.path.exists(file_path):
                    os.remove(file_path)
            except:
                pass
    
    def generate_filename(self, url):
        """根据URL生成文件名"""
        parsed = urlparse(url)
        domain = parsed.netloc.replace('www.', '')
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{domain}_pages_{timestamp}.pdf"
        # 清理文件名中的非法字符
        invalid_chars = '<>:"/\\|?*'
        for char in invalid_chars:
            filename = filename.replace(char, '_')
        return filename
    
    def process_paged_url(self, url, output_dir="./pdfs", custom_filename=None, keep_temp_files=False):
        """处理分页URL转PDF的完整流程"""
        temp_files = []
        
        try:
            # 验证URL
            if not self.validate_url(url):
                raise ValueError("无效的URL格式")
            
            # 创建输出目录
            os.makedirs(output_dir, exist_ok=True)
            
            # 获取页面内容
            html_content = self.get_page_content(url)
            
            # 提取各个页面
            pages, original_soup = self.extract_pages_from_html(html_content, url)
            
            if not pages:
                raise Exception("未找到任何页面内容")
            
            print(f"找到 {len(pages)} 个页面，开始转换...")
            
            # 为每个页面生成PDF
            pdf_files = []
            temp_dir = os.path.join(output_dir, "temp")
            os.makedirs(temp_dir, exist_ok=True)
            
            for page in pages:
                temp_pdf_path = os.path.join(temp_dir, f"page_{page['number']:03d}.pdf")
                temp_html_path = os.path.join(temp_dir, f"page_{page['number']:03d}.html")
                
                print(f"转换页面 {page['number']}: {page['id']}")
                
                # 创建只显示当前页面的完整HTML
                page_html = self.create_page_focused_html(
                    original_soup, 
                    page['div_element'], 
                    page['base_url']
                )
                
                # 保存HTML到临时文件
                with open(temp_html_path, 'w', encoding='utf-8') as f:
                    f.write(page_html)
                temp_files.append(temp_html_path)
                
                # 转换为PDF
                self.convert_page_to_pdf(page_html, temp_pdf_path)
                pdf_files.append(temp_pdf_path)
                temp_files.append(temp_pdf_path)
            
            # 生成最终文件名
            if custom_filename:
                final_filename = custom_filename if custom_filename.endswith('.pdf') else f"{custom_filename}.pdf"
            else:
                final_filename = self.generate_filename(url)
            
            final_output_path = os.path.join(output_dir, final_filename)
            
            # 合并PDF
            self.merge_pdfs(pdf_files, final_output_path)
            
            # 显示临时文件信息
            if keep_temp_files:
                print(f"\n📁 临时文件保存在: {os.path.abspath(temp_dir)}")
                print("包含以下文件:")
                for temp_file in temp_files:
                    if os.path.exists(temp_file):
                        print(f"   - {os.path.basename(temp_file)}")
            
            # 清理临时文件
            if not keep_temp_files:
                self.cleanup_temp_files(temp_files)
                # 删除临时目录
                try:
                    os.rmdir(temp_dir)
                except:
                    pass
            
            return final_output_path
            
        except Exception as e:
            # 出错时清理临时文件
            if not keep_temp_files:
                self.cleanup_temp_files(temp_files)
            raise e
        finally:
            # 关闭浏览器
            self.close_selenium()


def main():
    """主函数"""
    print("=" * 60)
    print("分页HTML转PDF工具")
    print("支持page-container结构的网页，每页单独转换后合并")
    print("=" * 60)
    
    converter = PagedHTMLToPDFConverter()
    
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
            
            # 询问输出目录
            print("\n请输入PDF保存目录 (直接回车使用默认目录 './pdfs'):")
            output_dir = input("目录: ").strip()
            if not output_dir:
                output_dir = "./pdfs"
            
            # 询问自定义文件名
            print("\n请输入PDF文件名 (直接回车使用自动生成的文件名):")
            custom_filename = input("文件名: ").strip()
            
            # 询问是否保留临时文件
            print("\n是否保留临时文件？(y/n，默认为n):")
            print("临时文件包括: 每页的HTML文件和PDF文件")
            keep_temp = input().strip().lower() in ['y', 'yes', '是']
            
            # 执行转换
            print(f"\n开始处理URL: {url}")
            output_path = converter.process_paged_url(
                url=url,
                output_dir=output_dir,
                custom_filename=custom_filename if custom_filename else None,
                keep_temp_files=keep_temp
            )
            
            print(f"\n✅ 转换成功！")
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
