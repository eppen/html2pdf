#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
HTML转PDF工具 - 使用reportlab库（纯Python实现）
"""

import os
import requests
from datetime import datetime
from urllib.parse import urlparse
from bs4 import BeautifulSoup
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import re


class HTMLToPDFConverter:
    """HTML转PDF转换器类 - 使用reportlab"""
    
    def __init__(self):
        """初始化转换器"""
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        self.styles = getSampleStyleSheet()
        self._setup_styles()
        
    def _setup_styles(self):
        """设置PDF样式"""
        # 创建自定义样式
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Title'],
            fontSize=18,
            spaceAfter=30,
        ))
        
        self.styles.add(ParagraphStyle(
            name='CustomHeading1',
            parent=self.styles['Heading1'],
            fontSize=14,
            spaceAfter=12,
        ))
        
        self.styles.add(ParagraphStyle(
            name='CustomNormal',
            parent=self.styles['Normal'],
            fontSize=12,
            spaceAfter=6,
        ))
        
    def validate_url(self, url):
        """验证URL是否有效"""
        try:
            result = urlparse(url)
            return all([result.scheme, result.netloc])
        except:
            return False
    
    def fetch_html(self, url):
        """从URL获取HTML内容"""
        try:
            print(f"正在获取页面内容: {url}")
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            response.encoding = response.apparent_encoding
            return response.text
        except requests.exceptions.RequestException as e:
            raise Exception(f"获取页面失败: {str(e)}")
    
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
    
    def html_to_text_elements(self, html_content):
        """将HTML内容转换为可用于PDF的文本元素"""
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # 移除脚本和样式标签
        for script in soup(["script", "style"]):
            script.decompose()
        
        elements = []
        
        # 获取标题
        title = soup.find('title')
        if title and title.text.strip():
            elements.append(Paragraph(title.text.strip(), self.styles['CustomTitle']))
            elements.append(Spacer(1, 12))
        
        # 处理主要内容
        body = soup.find('body') or soup
        self._process_element(body, elements)
        
        return elements
    
    def _process_element(self, element, elements):
        """递归处理HTML元素"""
        if element.name in ['h1', 'h2', 'h3', 'h4', 'h5', 'h6']:
            text = element.get_text().strip()
            if text:
                elements.append(Paragraph(text, self.styles['CustomHeading1']))
                elements.append(Spacer(1, 6))
        
        elif element.name == 'p':
            text = element.get_text().strip()
            if text:
                # 清理文本，移除多余的空白字符
                text = re.sub(r'\s+', ' ', text)
                elements.append(Paragraph(text, self.styles['CustomNormal']))
        
        elif element.name in ['div', 'section', 'article']:
            # 处理块级元素
            for child in element.children:
                if hasattr(child, 'name'):
                    self._process_element(child, elements)
        
        elif element.name == 'br':
            elements.append(Spacer(1, 6))
        
        # 处理其他包含文本的元素
        elif element.name and element.name not in ['script', 'style', 'meta', 'link']:
            if hasattr(element, 'children'):
                for child in element.children:
                    if hasattr(child, 'name'):
                        self._process_element(child, elements)
            else:
                text = str(element).strip()
                if text and len(text) > 10:  # 只处理有意义的文本
                    text = re.sub(r'\s+', ' ', text)
                    elements.append(Paragraph(text, self.styles['CustomNormal']))
    
    def convert_to_pdf(self, html_content, output_path, url=None):
        """将HTML内容转换为PDF"""
        try:
            print(f"正在转换为PDF: {output_path}")
            
            # 创建PDF文档
            doc = SimpleDocTemplate(
                output_path,
                pagesize=A4,
                rightMargin=72,
                leftMargin=72,
                topMargin=72,
                bottomMargin=18
            )
            
            # 转换HTML为文本元素
            elements = self.html_to_text_elements(html_content)
            
            # 如果没有提取到内容，添加基本信息
            if not elements:
                elements.append(Paragraph("HTML转PDF转换", self.styles['CustomTitle']))
                if url:
                    elements.append(Paragraph(f"来源: {url}", self.styles['CustomNormal']))
                elements.append(Paragraph("无法提取页面内容或页面为空", self.styles['CustomNormal']))
            else:
                # 在开头添加来源信息
                if url:
                    elements.insert(0, Spacer(1, 12))
                    elements.insert(0, Paragraph(f"来源: {url}", self.styles['CustomNormal']))
                    elements.insert(0, Spacer(1, 6))
            
            # 添加生成时间
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            elements.append(Spacer(1, 20))
            elements.append(Paragraph(f"生成时间: {timestamp}", self.styles['CustomNormal']))
            
            # 生成PDF
            doc.build(elements)
            return True
            
        except Exception as e:
            raise Exception(f"PDF转换失败: {str(e)}")
    
    def process_url(self, url, output_dir="./pdfs", custom_filename=None):
        """处理URL转PDF的完整流程"""
        # 验证URL
        if not self.validate_url(url):
            raise ValueError("无效的URL格式")
        
        # 创建输出目录
        os.makedirs(output_dir, exist_ok=True)
        
        # 获取HTML内容
        html_content = self.fetch_html(url)
        
        # 生成文件名
        if custom_filename:
            filename = custom_filename if custom_filename.endswith('.pdf') else f"{custom_filename}.pdf"
        else:
            filename = self.generate_filename(url)
        
        output_path = os.path.join(output_dir, filename)
        
        # 转换为PDF
        self.convert_to_pdf(html_content, output_path, url)
        
        return output_path


def main():
    """主函数"""
    print("=" * 50)
    print("HTML转PDF工具 (基于ReportLab)")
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
            output_path = converter.process_url(
                url=url,
                output_dir=output_dir,
                custom_filename=custom_filename if custom_filename else None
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
