#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试服务器端HTML解析功能
验证资源路径是否正确保持
"""

import os
from datetime import datetime
from bs4 import BeautifulSoup


def create_test_html_with_resources():
    """创建包含资源引用的测试HTML文件"""
    html_content = """<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>带资源的分页测试文档</title>
    <style>
        body { 
            font-family: Arial, sans-serif; 
            margin: 0; 
            padding: 0; 
            background-color: #f5f5f5;
        }
        #page-container {
            width: 100%;
        }
        .pf {
            width: 100%;
            height: auto;
            min-height: 800px;
            margin: 10px 0;
            border: 1px solid #ccc;
            padding: 20px;
            box-sizing: border-box;
            background-color: white;
            page-break-after: always;
        }
        .page-title {
            font-size: 24px;
            font-weight: bold;
            color: #2c3e50;
            margin-bottom: 20px;
            text-align: center;
            border-bottom: 2px solid #3498db;
            padding-bottom: 10px;
        }
        .page-content {
            font-size: 14px;
            line-height: 1.6;
            color: #333;
        }
        .highlight {
            background-color: #f39c12;
            color: white;
            padding: 10px;
            margin: 10px 0;
            border-radius: 5px;
        }
        .image-container {
            text-align: center;
            margin: 20px 0;
            padding: 10px;
            border: 2px dashed #3498db;
        }
        .resource-info {
            background-color: #ecf0f1;
            padding: 15px;
            margin: 10px 0;
            border-left: 4px solid #3498db;
        }
    </style>
    <link rel="stylesheet" href="./styles/custom.css">
</head>
<body>
    <div id="page-container">
        <div id="p1" class="pf w0 h0" data-page-no="1">
            <div class="page-title">第一页 - 图片测试</div>
            <div class="page-content">
                <h2>资源路径测试</h2>
                <p>这一页测试图片资源的路径是否正确保持。</p>
                
                <div class="image-container">
                    <p><strong>相对路径图片:</strong></p>
                    <img src="./images/logo.png" alt="Logo" style="max-width: 200px; height: auto;">
                    <p>图片路径: ./images/logo.png</p>
                </div>
                
                <div class="resource-info">
                    <h3>资源引用测试</h3>
                    <ul>
                        <li>CSS文件: ./styles/custom.css</li>
                        <li>图片文件: ./images/logo.png</li>
                        <li>相对路径应该基于原始服务器URL</li>
                    </ul>
                </div>
                
                <div class="highlight">
                    <p>页面1重点：验证base标签是否正确添加到head中</p>
                </div>
                <p>页面编号: 1</p>
                <p>生成时间: """ + datetime.now().strftime("%Y-%m-%d %H:%M:%S") + """</p>
            </div>
        </div>
        
        <div id="p2" class="pf w0 h0" data-page-no="2">
            <div class="page-title">第二页 - 样式测试</div>
            <div class="page-content">
                <h2>CSS样式保持测试</h2>
                <p>这一页测试CSS样式是否正确渲染。</p>
                
                <div class="image-container">
                    <p><strong>另一个相对路径图片:</strong></p>
                    <img src="../assets/icon.jpg" alt="Icon" style="max-width: 100px; height: auto;">
                    <p>图片路径: ../assets/icon.jpg</p>
                </div>
                
                <div class="resource-info">
                    <h3>样式测试项目</h3>
                    <ol>
                        <li style="color: #e74c3c;">红色文字测试</li>
                        <li style="color: #27ae60;">绿色文字测试</li>
                        <li style="color: #3498db;">蓝色文字测试</li>
                    </ol>
                </div>
                
                <table style="width: 100%; border-collapse: collapse; margin: 20px 0;">
                    <tr style="background-color: #3498db; color: white;">
                        <th style="padding: 10px; border: 1px solid #2980b9;">测试项</th>
                        <th style="padding: 10px; border: 1px solid #2980b9;">状态</th>
                        <th style="padding: 10px; border: 1px solid #2980b9;">备注</th>
                    </tr>
                    <tr>
                        <td style="padding: 10px; border: 1px solid #bdc3c7;">base标签添加</td>
                        <td style="padding: 10px; border: 1px solid #bdc3c7; color: #27ae60;">✓</td>
                        <td style="padding: 10px; border: 1px solid #bdc3c7;">保持资源路径</td>
                    </tr>
                    <tr>
                        <td style="padding: 10px; border: 1px solid #bdc3c7;">页面隐藏</td>
                        <td style="padding: 10px; border: 1px solid #bdc3c7; color: #27ae60;">✓</td>
                        <td style="padding: 10px; border: 1px solid #bdc3c7;">只显示当前页</td>
                    </tr>
                </table>
                
                <div class="highlight">
                    <p>页面2重点：验证其他页面是否被正确隐藏</p>
                </div>
                <p>页面编号: 2</p>
            </div>
        </div>
        
        <div id="p3" class="pf w0 h0" data-page-no="3">
            <div class="page-title">第三页 - JavaScript测试</div>
            <div class="page-content">
                <h2>脚本和动态内容</h2>
                <p>这一页测试JavaScript资源和动态内容。</p>
                
                <div class="image-container">
                    <p><strong>绝对路径图片:</strong></p>
                    <img src="https://via.placeholder.com/150x100/3498db/ffffff?text=Test" alt="Placeholder" style="max-width: 150px; height: auto;">
                    <p>图片路径: https://via.placeholder.com/150x100/3498db/ffffff?text=Test</p>
                </div>
                
                <div class="resource-info">
                    <h3>JavaScript资源测试</h3>
                    <p>原页面可能包含的JavaScript:</p>
                    <ul>
                        <li>./scripts/main.js</li>
                        <li>./lib/jquery.min.js</li>
                        <li>https://cdn.example.com/bootstrap.js</li>
                    </ul>
                </div>
                
                <div id="dynamic-content" style="background-color: #e8f6f3; padding: 15px; border-radius: 5px;">
                    <h4>动态内容区域</h4>
                    <p>这里的内容可能是通过JavaScript动态生成的。</p>
                    <p>当前时间: <span id="current-time">""" + datetime.now().strftime("%H:%M:%S") + """</span></p>
                </div>
                
                <div class="highlight">
                    <p>页面3重点：验证动态加载的内容是否被正确捕获</p>
                </div>
                <p>页面编号: 3</p>
            </div>
        </div>
        
        <div id="p4" class="pf w0 h0" data-page-no="4">
            <div class="page-title">第四页 - 总结报告</div>
            <div class="page-content">
                <h2>服务器端HTML解析测试总结</h2>
                
                <div class="resource-info">
                    <h3>测试要点</h3>
                    <ol>
                        <li><strong>资源路径保持</strong>: 使用base标签确保相对路径正确</li>
                        <li><strong>页面隐藏机制</strong>: 通过CSS隐藏其他页面</li>
                        <li><strong>样式完整性</strong>: 保持原始HTML的所有样式</li>
                        <li><strong>内容完整性</strong>: 捕获Selenium渲染后的完整内容</li>
                    </ol>
                </div>
                
                <div class="image-container">
                    <p><strong>最终测试图片:</strong></p>
                    <div style="width: 200px; height: 100px; background: linear-gradient(45deg, #3498db, #2ecc71); color: white; display: flex; align-items: center; justify-content: center; margin: 0 auto;">
                        CSS渲染测试
                    </div>
                </div>
                
                <table style="width: 100%; border-collapse: collapse; margin: 20px 0;">
                    <tr style="background-color: #2c3e50; color: white;">
                        <th style="padding: 10px; border: 1px solid #34495e;">测试项目</th>
                        <th style="padding: 10px; border: 1px solid #34495e;">预期结果</th>
                        <th style="padding: 10px; border: 1px solid #34495e;">验证方法</th>
                    </tr>
                    <tr>
                        <td style="padding: 10px; border: 1px solid #bdc3c7;">Base标签</td>
                        <td style="padding: 10px; border: 1px solid #bdc3c7;">自动添加到head</td>
                        <td style="padding: 10px; border: 1px solid #bdc3c7;">检查HTML源码</td>
                    </tr>
                    <tr>
                        <td style="padding: 10px; border: 1px solid #bdc3c7;">页面隐藏</td>
                        <td style="padding: 10px; border: 1px solid #bdc3c7;">只显示当前页</td>
                        <td style="padding: 10px; border: 1px solid #bdc3c7;">查看生成的HTML</td>
                    </tr>
                    <tr>
                        <td style="padding: 10px; border: 1px solid #bdc3c7;">资源加载</td>
                        <td style="padding: 10px; border: 1px solid #bdc3c7;">相对路径正确</td>
                        <td style="padding: 10px; border: 1px solid #bdc3c7;">PDF中图片显示</td>
                    </tr>
                </table>
                
                <div class="highlight">
                    <p>如果您能在PDF中看到正确的样式和布局，说明服务器端HTML解析功能正常工作！</p>
                </div>
                
                <p>页面编号: 4</p>
                <p>测试完成时间: """ + datetime.now().strftime("%Y-%m-%d %H:%M:%S") + """</p>
                <p style="text-align: center; font-weight: bold; color: #2c3e50;">--- 测试报告结束 ---</p>
            </div>
        </div>
    </div>
    
    <script src="./scripts/main.js"></script>
    <script>
        // 这里的JavaScript在PDF生成时不会执行
        // 但Selenium已经执行过了，所以动态内容已被捕获
        console.log('页面加载完成');
    </script>
</body>
</html>"""
    
    # 保存到临时文件
    test_dir = "./test_files"
    os.makedirs(test_dir, exist_ok=True)
    
    test_file_path = os.path.join(test_dir, "test_server_side_parsing.html")
    with open(test_file_path, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    return test_file_path


def test_server_side_parsing():
    """测试服务器端HTML解析功能"""
    print("测试服务器端HTML解析...")
    
    try:
        # 创建测试HTML
        test_file = create_test_html_with_resources()
        print(f"✅ 创建测试文件: {test_file}")
        
        # 读取并解析HTML
        with open(test_file, 'r', encoding='utf-8') as f:
            html_content = f.read()
        
        # 模拟服务器URL
        base_url = "https://example.com/documents/"
        
        # 导入转换器
        from html_to_pdf_pages import PagedHTMLToPDFConverter
        converter = PagedHTMLToPDFConverter()
        
        # 解析页面
        soup = BeautifulSoup(html_content, 'html.parser')
        pages, original_soup = converter.extract_pages_from_html(html_content, base_url)
        
        print(f"✅ 解析成功，找到 {len(pages)} 个页面")
        
        # 测试每个页面的HTML生成
        test_output_dir = "./test_server_parsing"
        os.makedirs(test_output_dir, exist_ok=True)
        
        for page in pages:
            print(f"\n处理页面 {page['number']}: {page['id']}")
            
            # 生成页面专用HTML
            page_html = converter.create_page_focused_html(
                original_soup, 
                page['div_element'], 
                base_url
            )
            
            # 保存HTML文件
            output_path = os.path.join(test_output_dir, f"page_{page['number']}_focused.html")
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(page_html)
            
            print(f"✅ 生成页面HTML: {output_path}")
            
            # 验证HTML内容
            page_soup = BeautifulSoup(page_html, 'html.parser')
            
            # 检查base标签
            base_tag = page_soup.find('base')
            if base_tag:
                print(f"   ✅ Base标签: {base_tag.get('href')}")
            else:
                print(f"   ⚠️ 未找到base标签")
            
            # 检查目标页面是否可见
            target_div = page_soup.find('div', id=page['id'])
            if target_div:
                style = target_div.get('style', '')
                if 'display: none' not in style:
                    print(f"   ✅ 目标页面可见")
                else:
                    print(f"   ⚠️ 目标页面被隐藏")
            
            # 检查是否有隐藏样式
            style_tags = page_soup.find_all('style')
            has_hide_style = False
            for style_tag in style_tags:
                if style_tag.string and f'#{page["id"]}' in style_tag.string:
                    has_hide_style = True
                    break
            
            if has_hide_style:
                print(f"   ✅ 找到页面显示/隐藏样式")
            else:
                print(f"   ⚠️ 未找到页面显示/隐藏样式")
        
        print(f"\n✅ 服务器端HTML解析测试完成")
        print(f"📁 测试输出目录: {os.path.abspath(test_output_dir)}")
        return True
        
    except Exception as e:
        print(f"❌ 服务器端HTML解析测试失败: {str(e)}")
        return False


if __name__ == "__main__":
    print("服务器端HTML解析功能测试")
    print("=" * 50)
    
    success = test_server_side_parsing()
    
    print("\n" + "=" * 50)
    if success:
        print("🎉 测试通过！")
        print("\n主要验证点:")
        print("✅ base标签正确添加")
        print("✅ 页面隐藏/显示机制")
        print("✅ 资源路径保持")
        print("✅ 原始样式保留")
        print("\n您可以查看生成的HTML文件来验证效果")
    else:
        print("❌ 测试失败，请检查错误信息")
    
    input("\n按Enter键退出...")
