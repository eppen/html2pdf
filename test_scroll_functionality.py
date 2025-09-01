#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试滚动功能 - 验证页面滚动到指定位置的功能
"""

import os
import sys
from html_to_pdf_pages import PagedHTMLToPDFConverter


def test_scroll_functionality():
    """测试滚动功能"""
    print("=" * 60)
    print("测试页面滚动功能")
    print("=" * 60)
    
    converter = PagedHTMLToPDFConverter()
    
    try:
        # 使用测试URL（您可以替换为实际要测试的URL）
        test_url = "https://ryebook.ptpress.cn/3c47bf00/"
        
        print(f"测试URL: {test_url}")
        print("初始化浏览器...")
        
        # 初始化浏览器（非headless模式以便观察滚动）
        if not converter.init_selenium(headless=False):
            print("❌ 浏览器初始化失败")
            return
        
        print("✅ 浏览器初始化成功")
        
        # 获取页面内容
        print("获取页面内容...")
        html_content = converter.get_page_content(test_url)
        
        # 提取页面信息
        print("提取页面信息...")
        pages, original_soup = converter.extract_pages_from_html(html_content, test_url)
        
        if not pages:
            print("❌ 未找到任何页面")
            return
            
        print(f"✅ 找到 {len(pages)} 个页面")
        
        # 测试滚动到不同页面
        test_pages = [1, 3, 5, 10] if len(pages) >= 10 else [1, 2, len(pages)]
        
        for page_num in test_pages:
            if page_num <= len(pages):
                print(f"\n--- 测试滚动到页面 {page_num} ---")
                
                # 测试滚动功能
                converter._scroll_to_page(page_num)
                
                # 等待用户观察（可选）
                input(f"滚动到页面 {page_num} 完成，按回车继续...")
        
        print("\n✅ 滚动功能测试完成")
        
    except Exception as e:
        print(f"❌ 测试过程中出错: {str(e)}")
        
    finally:
        # 关闭浏览器
        converter.close_selenium()
        print("浏览器已关闭")


def test_full_conversion_with_scroll():
    """测试完整的转换流程（包含滚动功能）"""
    print("\n" + "=" * 60)
    print("测试完整转换流程（包含滚动）")
    print("=" * 60)
    
    converter = PagedHTMLToPDFConverter()
    
    try:
        # 测试URL
        test_url = "https://ryebook.ptpress.cn/3c47bf00/"
        
        print(f"开始处理URL: {test_url}")
        
        # 执行转换
        output_path = converter.process_paged_url(
            url=test_url,
            output_dir="./test_scroll_output",
            custom_filename="test_with_scroll",
            keep_temp_files=True  # 保留临时文件以便检查
        )
        
        print(f"✅ 转换成功！")
        print(f"📁 PDF文件: {os.path.abspath(output_path)}")
        
    except Exception as e:
        print(f"❌ 转换失败: {str(e)}")


if __name__ == "__main__":
    print("选择测试模式:")
    print("1. 只测试滚动功能")
    print("2. 测试完整转换流程（包含滚动）")
    print("3. 两个测试都运行")
    
    choice = input("请输入选择 (1/2/3): ").strip()
    
    if choice == "1":
        test_scroll_functionality()
    elif choice == "2":
        test_full_conversion_with_scroll()
    elif choice == "3":
        test_scroll_functionality()
        test_full_conversion_with_scroll()
    else:
        print("无效选择，运行默认测试...")
        test_scroll_functionality()
