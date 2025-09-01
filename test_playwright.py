#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试使用Playwright的HTML转PDF功能
"""

import os
import sys
from datetime import datetime

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(__file__))

try:
    from html_to_pdf import HTMLToPDFConverter
except ImportError as e:
    print(f"导入失败: {e}")
    print("请确保html_to_pdf.py文件在同一目录下")
    sys.exit(1)


def test_single_page():
    """测试单页转换"""
    print("=" * 50)
    print("测试单页转换功能")
    print("=" * 50)
    
    converter = HTMLToPDFConverter()
    
    # 使用一个简单的测试页面
    test_url = "https://httpbin.org/html"
    
    try:
        print(f"测试URL: {test_url}")
        
        output_path = converter.process_url(
            url=test_url,
            output_dir="./test_pdfs",
            custom_filename="single_page_test",
            enable_pagination=False
        )
        
        print(f"✅ 单页转换成功！")
        print(f"📁 文件位置: {os.path.abspath(output_path)}")
        return True
        
    except Exception as e:
        print(f"❌ 单页转换失败: {str(e)}")
        return False


def test_pagination():
    """测试分页转换功能"""
    print("\n" + "=" * 50)
    print("测试分页转换功能")
    print("=" * 50)
    
    converter = HTMLToPDFConverter()
    
    # 可以换成其他有分页的网站进行测试
    print("请输入一个有分页的网站URL（或直接回车跳过此测试）:")
    test_url = input("URL: ").strip()
    
    if not test_url:
        print("跳过分页测试")
        return True
    
    try:
        print(f"测试分页URL: {test_url}")
        
        output_path = converter.process_url(
            url=test_url,
            output_dir="./test_pdfs",
            custom_filename="pagination_test",
            enable_pagination=True,
            max_pages=3  # 限制为3页以避免测试时间过长
        )
        
        print(f"✅ 分页转换成功！")
        print(f"📁 文件位置: {os.path.abspath(output_path)}")
        return True
        
    except Exception as e:
        print(f"❌ 分页转换失败: {str(e)}")
        return False


def test_playwright_basic():
    """测试Playwright基本功能"""
    print("=" * 50)
    print("测试Playwright基本功能")
    print("=" * 50)
    
    try:
        from playwright.sync_api import sync_playwright
        
        print("正在启动Playwright...")
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            
            # 访问一个简单的页面
            page.goto("https://httpbin.org/html")
            page.wait_for_load_state('networkidle')
            
            # 获取页面标题
            title = page.title()
            print(f"页面标题: {title}")
            
            # 获取页面内容长度
            content = page.content()
            print(f"页面内容长度: {len(content)} 字符")
            
            browser.close()
        
        print("✅ Playwright基本功能测试成功！")
        return True
        
    except Exception as e:
        print(f"❌ Playwright测试失败: {str(e)}")
        return False


def test_pdf_merge():
    """测试PDF合并功能"""
    print("\n" + "=" * 50)
    print("测试PDF合并功能")
    print("=" * 50)
    
    try:
        import PyPDF2
        from reportlab.pdfgen import canvas
        from reportlab.lib.pagesizes import letter
        
        # 创建测试目录
        test_dir = "./test_pdfs/merge_test"
        os.makedirs(test_dir, exist_ok=True)
        
        # 创建几个测试PDF文件
        test_files = []
        for i in range(3):
            filename = f"test_page_{i+1}.pdf"
            filepath = os.path.join(test_dir, filename)
            
            # 使用reportlab创建简单的PDF
            c = canvas.Canvas(filepath, pagesize=letter)
            c.drawString(100, 750, f"这是测试页面 {i+1}")
            c.drawString(100, 700, f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            c.save()
            
            test_files.append(filepath)
        
        # 测试合并
        converter = HTMLToPDFConverter()
        merged_path = os.path.join(test_dir, "merged_test.pdf")
        
        success = converter.merge_pdfs(test_files, merged_path)
        
        if success and os.path.exists(merged_path):
            print(f"✅ PDF合并测试成功！")
            print(f"📁 合并文件: {os.path.abspath(merged_path)}")
            return True
        else:
            print("❌ PDF合并测试失败")
            return False
            
    except Exception as e:
        print(f"❌ PDF合并测试失败: {str(e)}")
        return False


def main():
    """主测试函数"""
    print("HTML转PDF功能测试 (Playwright版本)")
    print("=" * 60)
    
    # 运行所有测试
    tests = [
        ("Playwright基本功能", test_playwright_basic),
        ("PDF合并功能", test_pdf_merge),
        ("单页转换功能", test_single_page),
        ("分页转换功能", test_pagination),
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n【{test_name}】")
        try:
            success = test_func()
            results.append((test_name, success))
        except KeyboardInterrupt:
            print(f"\n用户中断了 {test_name} 测试")
            results.append((test_name, False))
            break
        except Exception as e:
            print(f"❌ {test_name} 测试出错: {str(e)}")
            results.append((test_name, False))
    
    # 显示测试总结
    print("\n" + "=" * 60)
    print("测试总结:")
    print("-" * 60)
    
    passed = 0
    total = len(results)
    
    for test_name, success in results:
        status = "✅ 通过" if success else "❌ 失败"
        print(f"{test_name:<20} {status}")
        if success:
            passed += 1
    
    print("-" * 60)
    print(f"通过率: {passed}/{total} ({passed/total*100:.1f}%)")
    
    if passed == total:
        print("\n🎉 所有测试通过！您可以使用新的HTML转PDF程序了。")
        print("运行命令: python html_to_pdf.py")
    else:
        print(f"\n⚠️ {total-passed} 个测试失败，请检查上述错误信息。")
    
    print("\n程序功能说明:")
    print("1. 使用Playwright模拟浏览器获取网页内容")
    print("2. 支持自动检测和处理分页网站")
    print("3. 支持逐页生成PDF后自动合并")
    print("4. 如果Playwright失败会自动回退到requests")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n用户中断测试")
    except Exception as e:
        print(f"\n测试程序出错: {str(e)}")
    
    input("\n按Enter键退出...")
