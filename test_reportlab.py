#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试ReportLab版本的HTML转PDF功能
"""

import os
import requests
from datetime import datetime
from bs4 import BeautifulSoup
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer


def test_reportlab_basic():
    """测试ReportLab基本功能"""
    print("测试ReportLab基本功能...")
    
    try:
        # 创建输出目录
        output_dir = "./pdfs"
        os.makedirs(output_dir, exist_ok=True)
        
        # 生成文件名
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"reportlab_test_{timestamp}.pdf"
        output_path = os.path.join(output_dir, filename)
        
        # 创建PDF文档
        doc = SimpleDocTemplate(output_path, pagesize=A4)
        styles = getSampleStyleSheet()
        
        # 创建内容
        story = []
        story.append(Paragraph("ReportLab测试页面", styles['Title']))
        story.append(Spacer(1, 12))
        story.append(Paragraph("这是一个使用ReportLab生成的测试PDF文档。", styles['Normal']))
        story.append(Spacer(1, 12))
        story.append(Paragraph("功能测试:", styles['Heading1']))
        story.append(Paragraph("✅ PDF生成", styles['Normal']))
        story.append(Paragraph("✅ 中文支持", styles['Normal']))
        story.append(Paragraph("✅ 样式渲染", styles['Normal']))
        story.append(Spacer(1, 12))
        story.append(Paragraph(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", styles['Normal']))
        
        # 构建PDF
        doc.build(story)
        
        print(f"✅ ReportLab基本测试成功！")
        print(f"📁 文件位置: {os.path.abspath(output_path)}")
        return True
        
    except Exception as e:
        print(f"❌ ReportLab基本测试失败: {str(e)}")
        return False


def test_html_parsing():
    """测试HTML解析功能"""
    print("\n测试HTML解析功能...")
    
    try:
        # 测试HTML内容
        html_content = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>测试网页</title>
        </head>
        <body>
            <h1>主标题</h1>
            <p>这是第一段文字。</p>
            <h2>副标题</h2>
            <p>这是第二段文字，包含一些<strong>重要内容</strong>。</p>
            <div>
                <p>这是在div中的段落。</p>
            </div>
        </body>
        </html>
        """
        
        # 解析HTML
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # 获取文本内容
        title = soup.find('title')
        paragraphs = soup.find_all('p')
        headings = soup.find_all(['h1', 'h2', 'h3'])
        
        print(f"✅ 解析成功:")
        print(f"   标题: {title.text if title else '无'}")
        print(f"   段落数量: {len(paragraphs)}")
        print(f"   标题数量: {len(headings)}")
        
        return True
        
    except Exception as e:
        print(f"❌ HTML解析测试失败: {str(e)}")
        return False


def test_url_fetch():
    """测试URL获取功能"""
    print("\n测试URL获取功能...")
    
    try:
        # 使用一个简单的测试URL
        test_url = "https://httpbin.org/html"
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        print(f"正在获取: {test_url}")
        response = requests.get(test_url, headers=headers, timeout=10)
        response.raise_for_status()
        
        print(f"✅ URL获取成功:")
        print(f"   状态码: {response.status_code}")
        print(f"   内容长度: {len(response.text)} 字符")
        print(f"   编码: {response.encoding}")
        
        return True
        
    except Exception as e:
        print(f"❌ URL获取测试失败: {str(e)}")
        print("   这可能是网络连接问题，程序的其他功能仍然可用。")
        return False


def test_full_conversion():
    """测试完整的转换流程"""
    print("\n测试完整转换流程...")
    
    try:
        # 导入我们的转换器
        import sys
        sys.path.append('.')
        from html_to_pdf_reportlab import HTMLToPDFConverter
        
        converter = HTMLToPDFConverter()
        
        # 测试HTML内容
        html_content = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>完整测试页面</title>
        </head>
        <body>
            <h1>HTML转PDF完整测试</h1>
            <p>这个测试验证了从HTML内容到PDF文档的完整转换流程。</p>
            <h2>测试内容</h2>
            <p>包含多种HTML元素:</p>
            <p>• 标题和副标题</p>
            <p>• 普通段落文本</p>
            <p>• 各种格式的内容</p>
            <h3>技术细节</h3>
            <p>使用ReportLab库进行PDF生成，BeautifulSoup进行HTML解析。</p>
        </body>
        </html>
        """
        
        # 创建输出目录
        output_dir = "./pdfs"
        os.makedirs(output_dir, exist_ok=True)
        
        # 生成文件名
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"full_test_{timestamp}.pdf"
        output_path = os.path.join(output_dir, filename)
        
        # 执行转换
        converter.convert_to_pdf(html_content, output_path)
        
        print(f"✅ 完整转换测试成功！")
        print(f"📁 文件位置: {os.path.abspath(output_path)}")
        return True
        
    except Exception as e:
        print(f"❌ 完整转换测试失败: {str(e)}")
        return False


if __name__ == "__main__":
    print("HTML转PDF功能测试 (ReportLab版本)")
    print("=" * 50)
    
    # 运行所有测试
    tests = [
        ("ReportLab基本功能", test_reportlab_basic),
        ("HTML解析功能", test_html_parsing),
        ("URL获取功能", test_url_fetch),
        ("完整转换流程", test_full_conversion),
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n【{test_name}】")
        success = test_func()
        results.append((test_name, success))
    
    # 显示测试总结
    print("\n" + "=" * 50)
    print("测试总结:")
    print("-" * 50)
    
    all_passed = True
    for test_name, success in results:
        status = "✅ 通过" if success else "❌ 失败"
        print(f"{test_name:<20} {status}")
        if not success:
            all_passed = False
    
    print("-" * 50)
    if all_passed:
        print("🎉 所有测试通过！")
        print("您可以使用以下命令运行主程序:")
        print("python html_to_pdf_reportlab.py")
    else:
        print("⚠️ 某些测试失败，但基本功能可能仍然可用。")
        print("请检查上述错误信息。")
    
    input("\n按Enter键退出...")
