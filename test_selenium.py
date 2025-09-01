#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试Selenium版本的HTML转PDF功能
"""

import os
import time
from html_to_pdf_selenium import HTMLToPDFConverter


def test_selenium_basic():
    """测试Selenium基本功能"""
    print("测试Selenium基本功能...")
    
    converter = HTMLToPDFConverter()
    
    # 测试Selenium初始化
    if converter.init_selenium(headless=True):
        print("✅ Selenium初始化成功")
        
        try:
            # 测试简单页面获取
            test_url = "https://httpbin.org/html"
            html_content = converter.fetch_html_selenium(test_url)
            
            if html_content and len(html_content) > 100:
                print(f"✅ 页面获取成功，内容长度: {len(html_content)} 字符")
                
                # 测试PDF转换
                output_dir = "./test_pdfs"
                os.makedirs(output_dir, exist_ok=True)
                
                filename = f"selenium_test_{int(time.time())}.pdf"
                output_path = os.path.join(output_dir, filename)
                
                converter.convert_to_pdf(html_content, output_path)
                
                if os.path.exists(output_path):
                    print(f"✅ PDF转换成功: {output_path}")
                    result = True
                else:
                    print("❌ PDF文件未生成")
                    result = False
            else:
                print("❌ 页面内容获取失败")
                result = False
                
        except Exception as e:
            print(f"❌ 测试过程中出错: {str(e)}")
            result = False
        
        finally:
            converter.close_selenium()
            
    else:
        print("❌ Selenium初始化失败")
        result = False
    
    return result


def test_requests_fallback():
    """测试requests回退功能"""
    print("\n测试requests回退功能...")
    
    converter = HTMLToPDFConverter()
    
    try:
        # 直接使用requests模式
        test_url = "https://httpbin.org/html"
        html_content = converter.fetch_html_requests(test_url)
        
        if html_content and len(html_content) > 50:
            print(f"✅ requests获取成功，内容长度: {len(html_content)} 字符")
            
            # 测试PDF转换
            output_dir = "./test_pdfs"
            os.makedirs(output_dir, exist_ok=True)
            
            filename = f"requests_test_{int(time.time())}.pdf"
            output_path = os.path.join(output_dir, filename)
            
            converter.convert_to_pdf(html_content, output_path)
            
            if os.path.exists(output_path):
                print(f"✅ PDF转换成功: {output_path}")
                return True
            else:
                print("❌ PDF文件未生成")
                return False
        else:
            print("❌ requests获取失败")
            return False
            
    except Exception as e:
        print(f"❌ 测试过程中出错: {str(e)}")
        return False


def test_complete_workflow():
    """测试完整工作流程"""
    print("\n测试完整工作流程...")
    
    converter = HTMLToPDFConverter()
    
    try:
        # 初始化Selenium
        converter.init_selenium(headless=True)
        
        # 测试单页处理
        test_url = "https://httpbin.org/html"
        output_dir = "./test_pdfs"
        
        result = converter.process_url(
            url=test_url,
            output_dir=output_dir,
            custom_filename="workflow_test",
            use_pagination=False
        )
        
        if result and os.path.exists(result):
            print(f"✅ 完整工作流程测试成功: {result}")
            return True
        else:
            print("❌ 完整工作流程测试失败")
            return False
            
    except Exception as e:
        print(f"❌ 完整工作流程测试出错: {str(e)}")
        return False
    
    finally:
        converter.close_selenium()


def test_pdf_merge():
    """测试PDF合并功能"""
    print("\n测试PDF合并功能...")
    
    converter = HTMLToPDFConverter()
    
    try:
        # 创建几个测试PDF文件
        output_dir = "./test_pdfs"
        os.makedirs(output_dir, exist_ok=True)
        
        test_files = []
        for i in range(3):
            html_content = f"""
            <html>
            <head><title>测试页面 {i+1}</title></head>
            <body>
                <h1>这是第 {i+1} 页</h1>
                <p>这是测试内容，用于验证PDF合并功能。</p>
                <p>页面编号: {i+1}</p>
                <p>生成时间: {time.strftime('%Y-%m-%d %H:%M:%S')}</p>
            </body>
            </html>
            """
            
            filename = f"merge_test_page_{i+1}_{int(time.time())}.pdf"
            output_path = os.path.join(output_dir, filename)
            
            converter.convert_to_pdf(html_content, output_path)
            
            if os.path.exists(output_path):
                test_files.append(output_path)
                print(f"  创建测试文件: {filename}")
        
        if len(test_files) >= 2:
            # 测试合并
            merged_filename = f"merged_test_{int(time.time())}.pdf"
            merged_path = os.path.join(output_dir, merged_filename)
            
            converter.merge_pdfs(test_files, merged_path)
            
            if os.path.exists(merged_path):
                print(f"✅ PDF合并成功: {merged_path}")
                return True
            else:
                print("❌ 合并后的PDF文件未生成")
                return False
        else:
            print("❌ 测试PDF文件创建不足")
            return False
            
    except Exception as e:
        print(f"❌ PDF合并测试出错: {str(e)}")
        return False


if __name__ == "__main__":
    print("Selenium版本HTML转PDF功能测试")
    print("=" * 50)
    
    # 运行所有测试
    tests = [
        ("Selenium基本功能", test_selenium_basic),
        ("Requests回退功能", test_requests_fallback),
        ("完整工作流程", test_complete_workflow),
        ("PDF合并功能", test_pdf_merge),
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
        print("python html_to_pdf_selenium.py")
    else:
        print("⚠️ 某些测试失败，请检查上述错误信息。")
        print("注意：如果只是Selenium相关测试失败，requests功能可能仍然可用。")
    
    input("\n按Enter键退出...")
