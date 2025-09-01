#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试改进后的页面滚动和内容加载功能
支持动态加载内容的页面
"""

from html_to_pdf_pages import PagedHTMLToPDFConverter


def test_with_sample_url():
    """使用示例URL测试动态加载功能"""
    converter = PagedHTMLToPDFConverter()
    
    try:
        # 测试URL（您可以替换为实际的URL）
        test_url = "https://ryebook.ptpress.cn/3c47bf00/"
        
        print(f"测试URL: {test_url}")
        print("=" * 60)
        print("此版本改进了以下功能:")
        print("1. 完整滚动页面以加载所有动态内容")
        print("2. 支持非数字的data-page-no属性")
        print("3. 为每个页面单独滚动和加载内容")
        print("4. 增强的内容等待和加载机制")
        print("=" * 60)
        
        # 执行转换，保留临时文件以便检查
        output_path = converter.process_paged_url(
            url=test_url,
            output_dir="./test_dynamic_loading_output",
            custom_filename="test_dynamic_loading",
            keep_temp_files=True
        )
        
        print(f"\n✅ 转换成功！")
        print(f"📁 PDF文件: {output_path}")
        print(f"📁 临时文件目录: ./test_dynamic_loading_output/temp")
        print("\n建议检查临时文件中的HTML文件，确认内容是否正确加载")
        
    except Exception as e:
        print(f"❌ 转换失败: {str(e)}")
        import traceback
        traceback.print_exc()


def test_scroll_only():
    """只测试滚动功能（不转换PDF）"""
    converter = PagedHTMLToPDFConverter()
    
    try:
        test_url = "https://ryebook.ptpress.cn/3c47bf00/"
        
        print(f"测试URL: {test_url}")
        print("=" * 60)
        print("只测试滚动和内容加载功能...")
        
        # 初始化浏览器
        if not converter.init_selenium(headless=False):  # 非headless模式观察滚动
            print("❌ 浏览器初始化失败")
            return
        
        print("✅ 浏览器初始化成功")
        
        # 获取页面内容（会自动完整滚动）
        print("获取页面内容并完整滚动...")
        html_content = converter.get_page_content(test_url)
        
        # 提取页面信息
        print("提取页面信息...")
        pages, original_soup = converter.extract_pages_from_html(html_content, test_url)
        
        if not pages:
            print("❌ 未找到任何页面")
            return
            
        print(f"✅ 找到 {len(pages)} 个页面")
        for page in pages[:5]:  # 只显示前5个页面的信息
            print(f"  页面 {page['number']}: {page['id']} (data-page-no: {page['data_page_no']})")
        
        # 测试滚动到不同页面
        test_pages = [1, 3, 5] if len(pages) >= 5 else [1, min(2, len(pages))]
        
        for page_num in test_pages:
            if page_num <= len(pages):
                page = pages[page_num - 1]
                print(f"\n--- 测试滚动到页面 {page_num} (data-page-no: {page['data_page_no']}) ---")
                
                # 测试滚动功能
                converter._scroll_to_page(page_num, page['data_page_no'])
                
                # 等待用户观察（可选）
                input(f"滚动到页面 {page_num} 完成，按回车继续...")
        
        print("\n✅ 滚动功能测试完成")
        
    except Exception as e:
        print(f"❌ 测试过程中出错: {str(e)}")
        import traceback
        traceback.print_exc()
        
    finally:
        # 关闭浏览器
        converter.close_selenium()
        print("浏览器已关闭")


if __name__ == "__main__":
    print("改进后的转换测试")
    print("选择测试模式:")
    print("1. 完整转换测试（推荐）")
    print("2. 只测试滚动功能")
    
    choice = input("请输入选择 (1/2): ").strip()
    
    if choice == "1":
        test_with_sample_url()
    elif choice == "2":
        test_scroll_only()
    else:
        print("无效选择，运行默认测试...")
        test_with_sample_url()
