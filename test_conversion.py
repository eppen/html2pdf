#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
简单测试 - HTML转PDF (使用weasyprint)
"""

import os
import requests
import weasyprint
from datetime import datetime


def test_weasyprint():
    """测试weasyprint转换功能"""
    print("测试HTML转PDF功能 (WeasyPrint版本)")
    print("-" * 40)
    
    # 简单的HTML内容测试
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>测试页面</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 40px; }
            h1 { color: #2c3e50; }
            p { line-height: 1.6; }
            .highlight { background-color: #f39c12; color: white; padding: 10px; }
        </style>
    </head>
    <body>
        <h1>HTML转PDF测试</h1>
        <p>这是一个测试页面，用于验证HTML转PDF功能是否正常工作。</p>
        <div class="highlight">
            <p>这段文字有特殊样式，用于测试CSS渲染。</p>
        </div>
        <p>生成时间: """ + datetime.now().strftime("%Y-%m-%d %H:%M:%S") + """</p>
    </body>
    </html>
    """
    
    try:
        # 创建输出目录
        output_dir = "./pdfs"
        os.makedirs(output_dir, exist_ok=True)
        
        # 生成文件名
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"test_{timestamp}.pdf"
        output_path = os.path.join(output_dir, filename)
        
        print("正在转换HTML为PDF...")
        
        # 转换为PDF
        html_doc = weasyprint.HTML(string=html_content)
        html_doc.write_pdf(output_path)
        
        print(f"✅ 测试成功！")
        print(f"📁 PDF文件: {os.path.abspath(output_path)}")
        
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {str(e)}")
        return False


def test_url_to_pdf():
    """测试从URL转换为PDF"""
    print("\n" + "=" * 40)
    print("测试从URL转换PDF")
    print("=" * 40)
    
    # 使用一个简单的测试页面
    url = input("请输入要测试的URL (直接回车使用默认测试地址): ").strip()
    if not url:
        url = "https://httpbin.org/html"  # 一个简单的测试HTML页面
    
    try:
        print(f"正在获取页面: {url}")
        
        # 获取HTML内容
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()
        
        # 创建输出目录
        output_dir = "./pdfs"
        os.makedirs(output_dir, exist_ok=True)
        
        # 生成文件名
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"url_test_{timestamp}.pdf"
        output_path = os.path.join(output_dir, filename)
        
        print("正在转换为PDF...")
        
        # 转换为PDF
        html_doc = weasyprint.HTML(string=response.text, base_url=url)
        html_doc.write_pdf(output_path)
        
        print(f"✅ URL转换成功！")
        print(f"📁 PDF文件: {os.path.abspath(output_path)}")
        
        return True
        
    except Exception as e:
        print(f"❌ URL转换失败: {str(e)}")
        return False


if __name__ == "__main__":
    print("HTML转PDF功能测试")
    print("=" * 50)
    
    # 测试1: 基本HTML转PDF
    success1 = test_weasyprint()
    
    # 测试2: URL转PDF
    success2 = test_url_to_pdf()
    
    print("\n" + "=" * 50)
    print("测试总结:")
    print(f"基本转换测试: {'✅ 成功' if success1 else '❌ 失败'}")
    print(f"URL转换测试:  {'✅ 成功' if success2 else '❌ 失败'}")
    
    if success1 and success2:
        print("\n🎉 所有测试通过！您可以使用 html_to_pdf_weasyprint.py 程序了。")
    else:
        print("\n⚠️ 某些测试失败，请检查错误信息。")
    
    input("\n按Enter键退出...")
