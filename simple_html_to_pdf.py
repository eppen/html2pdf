#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
简化版HTML转PDF工具 - 用于快速测试
"""

import os
import requests
import pdfkit
from datetime import datetime


def simple_html_to_pdf():
    """简化版HTML转PDF函数"""
    print("简化版HTML转PDF工具")
    print("-" * 30)
    
    # 获取URL
    url = input("请输入网页URL: ").strip()
    if not url:
        print("URL不能为空")
        return
    
    try:
        # 获取HTML内容
        print("正在获取网页内容...")
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()
        
        # 生成文件名
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"webpage_{timestamp}.pdf"
        
        # 创建输出目录
        output_dir = "./pdfs"
        os.makedirs(output_dir, exist_ok=True)
        output_path = os.path.join(output_dir, filename)
        
        # 转换为PDF
        print("正在转换为PDF...")
        options = {
            'page-size': 'A4',
            'margin-top': '0.75in',
            'margin-right': '0.75in',
            'margin-bottom': '0.75in',
            'margin-left': '0.75in',
            'encoding': "UTF-8",
        }
        
        pdfkit.from_string(response.text, output_path, options=options)
        
        print(f"✅ 转换成功!")
        print(f"📁 PDF文件: {os.path.abspath(output_path)}")
        
    except Exception as e:
        print(f"❌ 错误: {str(e)}")


if __name__ == "__main__":
    simple_html_to_pdf()
