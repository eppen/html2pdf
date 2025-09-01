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


class HTMLToPDFConverter:
    """HTML转PDF转换器类"""
    
    def __init__(self):
        """初始化转换器"""
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        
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
