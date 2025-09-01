#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
分页HTML转PDF演示程序
展示如何使用html_to_pdf_pages.py处理分页网站
"""

import os
from html_to_pdf_pages import PagedHTMLToPDFConverter


def demo_with_test_file():
    """使用测试文件进行演示"""
    print("=" * 60)
    print("分页HTML转PDF演示")
    print("=" * 60)
    
    # 创建测试HTML文件路径
    test_file_path = "./test_files/test_paged_document.html"
    
    if not os.path.exists(test_file_path):
        print("❌ 测试文件不存在，请先运行 test_pages.py 创建测试文件")
        return
    
    # 转换为file URL
    file_url = f"file:///{os.path.abspath(test_file_path).replace(os.sep, '/')}"
    print(f"📄 测试文件URL: {file_url}")
    
    # 创建转换器
    converter = PagedHTMLToPDFConverter()
    
    try:
        print(f"\n🚀 开始转换...")
        
        # 执行转换，保留临时文件
        output_path = converter.process_paged_url(
            url=file_url,
            output_dir="./demo_output",
            custom_filename="demo_paged_document",
            keep_temp_files=True  # 保留临时文件
        )
        
        print(f"\n✅ 转换完成！")
        print(f"📁 最终PDF: {os.path.abspath(output_path)}")
        
        # 显示临时文件信息
        temp_dir = "./demo_output/temp"
        if os.path.exists(temp_dir):
            print(f"\n📂 临时文件目录: {os.path.abspath(temp_dir)}")
            print("包含以下文件:")
            
            files = os.listdir(temp_dir)
            html_files = [f for f in files if f.endswith('.html')]
            pdf_files = [f for f in files if f.endswith('.pdf')]
            
            print("   HTML文件:")
            for html_file in sorted(html_files):
                print(f"      - {html_file}")
            
            print("   PDF文件:")
            for pdf_file in sorted(pdf_files):
                print(f"      - {pdf_file}")
        
        return True
        
    except Exception as e:
        print(f"❌ 转换失败: {str(e)}")
        return False


def demo_with_url():
    """使用真实URL进行演示"""
    print("\n" + "=" * 60)
    print("真实网站转换演示")
    print("=" * 60)
    
    print("请输入一个包含分页结构的网站URL:")
    print("(例如: 一些文档网站、报告网站等)")
    url = input("URL: ").strip()
    
    if not url:
        print("未输入URL，跳过真实网站演示")
        return True
    
    converter = PagedHTMLToPDFConverter()
    
    try:
        print(f"\n🚀 开始转换: {url}")
        
        output_path = converter.process_paged_url(
            url=url,
            output_dir="./demo_output",
            custom_filename="real_website_demo",
            keep_temp_files=True
        )
        
        print(f"\n✅ 转换完成！")
        print(f"📁 最终PDF: {os.path.abspath(output_path)}")
        
        return True
        
    except Exception as e:
        print(f"❌ 转换失败: {str(e)}")
        print("可能的原因:")
        print("1. 网站不包含page-container结构")
        print("2. 网络连接问题")
        print("3. 网站需要特殊权限或登录")
        return False


def main():
    """主函数"""
    print("分页HTML转PDF功能演示")
    
    # 检查依赖
    print("\n🔍 检查依赖...")
    try:
        import selenium
        import pdfkit
        from PyPDF2 import PdfMerger
        print("✅ 所有依赖已安装")
    except ImportError as e:
        print(f"❌ 缺少依赖: {e}")
        print("请运行: pip install selenium pdfkit PyPDF2 webdriver-manager beautifulsoup4")
        return
    
    # 检查wkhtmltopdf
    import subprocess
    try:
        subprocess.run(['wkhtmltopdf', '--version'], capture_output=True, check=True)
        print("✅ wkhtmltopdf已安装")
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("⚠️ wkhtmltopdf未安装，某些功能可能无法使用")
        print("请访问 https://wkhtmltopdf.org/downloads.html 下载安装")
    
    # 演示1: 使用测试文件
    success1 = demo_with_test_file()
    
    # 演示2: 使用真实URL (可选)
    if success1:
        print("\n" + "=" * 60)
        print("是否要尝试真实网站转换？(y/n)")
        choice = input().strip().lower()
        if choice in ['y', 'yes', '是']:
            demo_with_url()
    
    print("\n" + "=" * 60)
    print("演示完成!")
    print("\n使用说明:")
    print("1. 运行 python html_to_pdf_pages.py 启动主程序")
    print("2. 输入包含page-container结构的网站URL")
    print("3. 程序会自动识别各个页面并生成PDF")
    print("4. 选择保留临时文件可以查看每页的HTML和PDF")
    
    input("\n按Enter键退出...")


if __name__ == "__main__":
    main()
