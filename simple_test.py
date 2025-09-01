#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
简单测试 - 不使用Selenium，直接测试HTML解析和PDF生成
"""

import os
from datetime import datetime
from bs4 import BeautifulSoup


def test_html_to_pdf_without_selenium():
    """不使用Selenium测试HTML解析和PDF生成"""
    print("测试HTML解析和PDF生成功能（不使用Selenium）")
    print("-" * 50)
    
    # 读取测试HTML文件
    test_file_path = "./test_files/test_paged_document.html"
    
    if not os.path.exists(test_file_path):
        print("❌ 测试文件不存在")
        return False
    
    try:
        # 读取HTML内容
        with open(test_file_path, 'r', encoding='utf-8') as f:
            html_content = f.read()
        
        print(f"✅ 读取HTML文件成功，长度: {len(html_content)} 字符")
        
        # 解析HTML
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # 查找page-container
        page_container = soup.find('div', id='page-container')
        if not page_container:
            print("❌ 未找到page-container")
            return False
        
        print("✅ 找到page-container")
        
        # 查找页面div
        page_divs = page_container.find_all('div', attrs={'data-page-no': True})
        print(f"✅ 找到 {len(page_divs)} 个页面div")
        
        # 获取head内容
        head = soup.find('head')
        head_content = str(head) if head else "<head></head>"
        print(f"✅ 获取head内容，长度: {len(head_content)} 字符")
        
        # 创建输出目录
        output_dir = "./simple_test_output"
        temp_dir = os.path.join(output_dir, "temp")
        os.makedirs(temp_dir, exist_ok=True)
        
        # 为每个页面创建独立的HTML文件
        for i, page_div in enumerate(page_divs, 1):
            page_id = page_div.get('id', f'page_{i}')
            
            # 创建独立的HTML
            standalone_html = f"""<!DOCTYPE html>
<html>
{head_content}
<body>
    <div style="margin: 0; padding: 20px;">
        {str(page_div)}
    </div>
</body>
</html>"""
            
            # 保存HTML文件
            html_file_path = os.path.join(temp_dir, f"page_{i:03d}.html")
            with open(html_file_path, 'w', encoding='utf-8') as f:
                f.write(standalone_html)
            
            print(f"✅ 创建页面 {i} HTML: {html_file_path}")
        
        print(f"\n✅ 所有测试通过！")
        print(f"📁 输出目录: {os.path.abspath(temp_dir)}")
        print("生成的文件:")
        
        for file in os.listdir(temp_dir):
            print(f"   - {file}")
        
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {str(e)}")
        return False


def test_pdf_generation():
    """测试PDF生成功能"""
    print("\n" + "=" * 50)
    print("测试PDF生成功能")
    print("=" * 50)
    
    try:
        # 检查是否安装了pdfkit
        import pdfkit
        print("✅ pdfkit已安装")
        
        # 检查wkhtmltopdf
        import subprocess
        try:
            result = subprocess.run(['wkhtmltopdf', '--version'], 
                                  capture_output=True, text=True, check=True)
            print("✅ wkhtmltopdf已安装")
            print(f"   版本信息: {result.stdout.split()[1] if result.stdout else 'Unknown'}")
        except (subprocess.CalledProcessError, FileNotFoundError):
            print("❌ wkhtmltopdf未安装")
            print("请访问 https://wkhtmltopdf.org/downloads.html 下载安装")
            return False
        
        # 测试简单的HTML转PDF
        test_html = """<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>PDF测试</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 40px; }
        h1 { color: #2c3e50; }
    </style>
</head>
<body>
    <h1>PDF生成测试</h1>
    <p>这是一个简单的PDF生成测试。</p>
    <p>生成时间: """ + datetime.now().strftime("%Y-%m-%d %H:%M:%S") + """</p>
</body>
</html>"""
        
        output_dir = "./simple_test_output"
        os.makedirs(output_dir, exist_ok=True)
        
        pdf_path = os.path.join(output_dir, "test_simple.pdf")
        
        options = {
            'page-size': 'A4',
            'margin-top': '0.5in',
            'margin-right': '0.5in',
            'margin-bottom': '0.5in',
            'margin-left': '0.5in',
            'encoding': "UTF-8",
        }
        
        pdfkit.from_string(test_html, pdf_path, options=options)
        
        if os.path.exists(pdf_path):
            file_size = os.path.getsize(pdf_path)
            print(f"✅ PDF生成成功: {pdf_path}")
            print(f"   文件大小: {file_size} 字节")
            return True
        else:
            print("❌ PDF文件未生成")
            return False
        
    except ImportError:
        print("❌ pdfkit未安装")
        print("请运行: pip install pdfkit")
        return False
    except Exception as e:
        print(f"❌ PDF生成失败: {str(e)}")
        return False


def main():
    """主函数"""
    print("HTML转PDF简单测试")
    print("=" * 50)
    
    # 测试1: HTML解析
    success1 = test_html_to_pdf_without_selenium()
    
    # 测试2: PDF生成
    success2 = test_pdf_generation()
    
    # 总结
    print("\n" + "=" * 50)
    print("测试总结:")
    print("-" * 50)
    print(f"HTML解析测试:     {'✅ 通过' if success1 else '❌ 失败'}")
    print(f"PDF生成测试:      {'✅ 通过' if success2 else '❌ 失败'}")
    print("-" * 50)
    
    if success1 and success2:
        print("🎉 所有基础功能正常！")
        print("\n下一步可以:")
        print("1. 运行 python html_to_pdf_pages.py 使用完整功能")
        print("2. 运行 python demo.py 查看演示")
    else:
        print("⚠️ 某些功能异常，请检查依赖安装")
    
    input("\n按Enter键退出...")


if __name__ == "__main__":
    main()
