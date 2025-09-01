#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
分页HTML转PDF工具演示程序
"""

import os
from html_to_pdf_pages import PagedHTMLToPDFConverter


def demo_with_test_file():
    """使用本地测试文件演示功能"""
    print("🚀 分页HTML转PDF工具演示")
    print("=" * 50)
    
    # 检查测试文件是否存在
    test_file = "./test_files/test_server_side_parsing.html"
    if not os.path.exists(test_file):
        print("❌ 测试文件不存在，请先运行 test_server_parsing.py 生成测试文件")
        return False
    
    try:
        # 创建转换器
        converter = PagedHTMLToPDFConverter()
        
        # 转换测试文件
        file_url = f"file:///{os.path.abspath(test_file).replace(os.sep, '/')}"
        print(f"📄 测试文件: {test_file}")
        print(f"🌐 文件URL: {file_url}")
        
        output_path = converter.process_paged_url(
            url=file_url,
            output_dir="./demo_output",
            custom_filename="demo_paged_document",
            keep_temp_files=True
        )
        
        print(f"\n✅ 演示完成！")
        print(f"📁 输出文件: {os.path.abspath(output_path)}")
        print(f"📁 临时文件: ./demo_output/temp/")
        
        # 显示输出文件信息
        if os.path.exists(output_path):
            file_size = os.path.getsize(output_path) / 1024  # KB
            print(f"📊 PDF文件大小: {file_size:.1f} KB")
        
        # 列出临时文件
        temp_dir = "./demo_output/temp"
        if os.path.exists(temp_dir):
            temp_files = os.listdir(temp_dir)
            print(f"📋 临时文件列表:")
            for file in sorted(temp_files):
                print(f"   - {file}")
        
        return True
        
    except Exception as e:
        print(f"❌ 演示失败: {str(e)}")
        return False


def demo_with_url():
    """使用在线URL演示功能"""
    print("\n🌐 在线URL转换演示")
    print("=" * 50)
    
    print("请输入一个包含分页结构的网页URL")
    print("或直接回车跳过此演示")
    url = input("URL: ").strip()
    
    if not url:
        print("⏭️ 跳过在线URL演示")
        return True
    
    try:
        converter = PagedHTMLToPDFConverter()
        
        output_path = converter.process_paged_url(
            url=url,
            output_dir="./demo_output",
            custom_filename="online_demo",
            keep_temp_files=True
        )
        
        print(f"\n✅ 在线演示完成！")
        print(f"📁 输出文件: {os.path.abspath(output_path)}")
        
        return True
        
    except Exception as e:
        print(f"❌ 在线演示失败: {str(e)}")
        print("💡 可能的原因:")
        print("   - 网页不包含page-container结构")
        print("   - 网络连接问题")
        print("   - wkhtmltopdf未安装")
        return False


def check_dependencies():
    """检查依赖项"""
    print("🔍 检查依赖项...")
    
    dependencies = []
    
    # 检查Python包
    try:
        import selenium
        dependencies.append(("Selenium", "✅"))
    except ImportError:
        dependencies.append(("Selenium", "❌"))
    
    try:
        import pdfkit
        dependencies.append(("pdfkit", "✅"))
    except ImportError:
        dependencies.append(("pdfkit", "❌"))
    
    try:
        from PyPDF2 import PdfMerger
        dependencies.append(("PyPDF2", "✅"))
    except ImportError:
        dependencies.append(("PyPDF2", "❌"))
    
    try:
        from bs4 import BeautifulSoup
        dependencies.append(("BeautifulSoup4", "✅"))
    except ImportError:
        dependencies.append(("BeautifulSoup4", "❌"))
    
    # 检查wkhtmltopdf
    import subprocess
    try:
        result = subprocess.run(['wkhtmltopdf', '--version'], 
                              capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            dependencies.append(("wkhtmltopdf", "✅"))
        else:
            dependencies.append(("wkhtmltopdf", "❌"))
    except:
        dependencies.append(("wkhtmltopdf", "❌"))
    
    # 显示结果
    print("\n依赖项检查结果:")
    for dep, status in dependencies:
        print(f"   {dep:<15} {status}")
    
    # 检查是否所有依赖都满足
    all_ok = all(status == "✅" for _, status in dependencies)
    
    if not all_ok:
        print("\n⚠️ 部分依赖项缺失，请安装后再运行演示")
        print("安装命令:")
        print("pip install selenium webdriver-manager beautifulsoup4 pdfkit PyPDF2")
        print("wkhtmltopdf: https://wkhtmltopdf.org/downloads.html")
    
    return all_ok


def main():
    """主演示函数"""
    print("🎯 分页HTML转PDF工具 - 完整演示")
    print("=" * 60)
    print("此演示程序将展示以下功能:")
    print("✅ 服务器端资源路径保持")
    print("✅ 智能页面识别和分割")
    print("✅ CSS样式完整保留")
    print("✅ PDF生成和合并")
    print("✅ 临时文件管理")
    print("=" * 60)
    
    # 检查依赖项
    if not check_dependencies():
        input("\n按Enter键退出...")
        return
    
    print("\n✅ 所有依赖项检查通过！")
    
    # 运行演示
    demos = [
        ("本地文件演示", demo_with_test_file),
        ("在线URL演示", demo_with_url),
    ]
    
    results = []
    for demo_name, demo_func in demos:
        print(f"\n{'='*20} {demo_name} {'='*20}")
        success = demo_func()
        results.append((demo_name, success))
    
    # 显示总结
    print("\n" + "=" * 60)
    print("演示总结:")
    print("-" * 60)
    
    for demo_name, success in results:
        status = "✅ 成功" if success else "❌ 失败"
        print(f"{demo_name:<15} {status}")
    
    print("-" * 60)
    print("📁 所有输出文件保存在: ./demo_output/")
    print("📖 详细说明请查看: README_Pages.md")
    
    if any(success for _, success in results):
        print("\n🎉 至少一个演示成功！工具可以正常使用。")
    else:
        print("\n⚠️ 所有演示都失败了，请检查依赖项和配置。")
    
    input("\n按Enter键退出...")


if __name__ == "__main__":
    main()
