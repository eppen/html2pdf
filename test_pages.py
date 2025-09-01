#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
分页HTML转PDF功能测试
"""

import os
import tempfile
from datetime import datetime
from bs4 import BeautifulSoup


def create_test_html():
    """创建一个测试用的分页HTML文件"""
    html_content = """<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>分页测试文档</title>
    <style>
        body { 
            font-family: Arial, sans-serif; 
            margin: 0; 
            padding: 0; 
        }
        #page-container {
            width: 100%;
        }
        .pf {
            width: 100%;
            height: 2757px;
            margin: 10px 0;
            border: 1px solid #ccc;
            padding: 20px;
            box-sizing: border-box;
            page-break-after: always;
        }
        .page-title {
            font-size: 24px;
            font-weight: bold;
            color: #2c3e50;
            margin-bottom: 20px;
            text-align: center;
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
    </style>
</head>
<body>
    <div id="page-container">
        <div id="p1" class="pf w0 h0" data-page-no="1">
            <div class="page-title">第一页 - 封面</div>
            <div class="page-content">
                <h2>分页HTML转PDF测试文档</h2>
                <p>这是一个测试文档，用于验证分页HTML转PDF功能。</p>
                <div class="highlight">
                    <p>这是第一页的重点内容。</p>
                </div>
                <p>生成时间: """ + datetime.now().strftime("%Y-%m-%d %H:%M:%S") + """</p>
                <p>页面编号: 1</p>
            </div>
        </div>
        
        <div id="p2" class="pf w0 h0" data-page-no="2">
            <div class="page-title">第二页 - 内容页</div>
            <div class="page-content">
                <h2>主要内容</h2>
                <p>这是第二页的内容，包含更多详细信息。</p>
                <ul>
                    <li>功能测试项目1</li>
                    <li>功能测试项目2</li>
                    <li>功能测试项目3</li>
                </ul>
                <div class="highlight">
                    <p>这是第二页的重点内容，用于测试样式渲染。</p>
                </div>
                <p>页面编号: 2</p>
            </div>
        </div>
        
        <div id="p3" class="pf w0 h0" data-page-no="3">
            <div class="page-title">第三页 - 数据页</div>
            <div class="page-content">
                <h2>数据统计</h2>
                <table border="1" style="width: 100%; border-collapse: collapse;">
                    <tr>
                        <th style="padding: 10px; background-color: #3498db; color: white;">项目</th>
                        <th style="padding: 10px; background-color: #3498db; color: white;">数值</th>
                        <th style="padding: 10px; background-color: #3498db; color: white;">说明</th>
                    </tr>
                    <tr>
                        <td style="padding: 10px;">测试项目A</td>
                        <td style="padding: 10px;">100</td>
                        <td style="padding: 10px;">正常</td>
                    </tr>
                    <tr>
                        <td style="padding: 10px;">测试项目B</td>
                        <td style="padding: 10px;">95</td>
                        <td style="padding: 10px;">良好</td>
                    </tr>
                </table>
                <div class="highlight">
                    <p>数据页重点：所有测试项目均通过验证。</p>
                </div>
                <p>页面编号: 3</p>
            </div>
        </div>
        
        <div id="p4" class="pf w0 h0" data-page-no="4">
            <div class="page-title">第四页 - 总结</div>
            <div class="page-content">
                <h2>测试总结</h2>
                <p>本次分页HTML转PDF测试包含以下特性：</p>
                <ol>
                    <li><strong>页面识别</strong>：正确识别page-container下的各个页面div</li>
                    <li><strong>样式保持</strong>：保持原有的CSS样式</li>
                    <li><strong>内容完整</strong>：每页内容完整转换</li>
                    <li><strong>PDF合并</strong>：所有页面合并为单一PDF文件</li>
                </ol>
                <div class="highlight">
                    <p>测试结果：如果您能看到这个PDF，说明功能运行正常！</p>
                </div>
                <p>页面编号: 4</p>
                <p>测试完成时间: """ + datetime.now().strftime("%Y-%m-%d %H:%M:%S") + """</p>
            </div>
        </div>
    </div>
</body>
</html>"""
    
    # 保存到临时文件
    temp_dir = "./test_files"
    os.makedirs(temp_dir, exist_ok=True)
    
    test_file_path = os.path.join(temp_dir, "test_paged_document.html")
    with open(test_file_path, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    return test_file_path


def test_page_extraction():
    """测试页面提取功能"""
    print("测试页面提取功能...")
    
    try:
        # 创建测试HTML
        test_file = create_test_html()
        print(f"✅ 创建测试文件: {test_file}")
        
        # 读取并解析HTML
        with open(test_file, 'r', encoding='utf-8') as f:
            html_content = f.read()
        
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # 查找page-container
        page_container = soup.find('div', id='page-container')
        if page_container:
            print("✅ 找到page-container")
        else:
            print("❌ 未找到page-container")
            return False
        
        # 查找页面div
        page_divs = page_container.find_all('div', attrs={'data-page-no': True})
        print(f"✅ 找到 {len(page_divs)} 个页面div")
        
        for i, div in enumerate(page_divs, 1):
            page_id = div.get('id')
            page_no = div.get('data-page-no')
            print(f"   页面 {i}: id={page_id}, data-page-no={page_no}")
        
        return True
        
    except Exception as e:
        print(f"❌ 页面提取测试失败: {str(e)}")
        return False


def test_conversion_with_file():
    """使用本地文件测试转换功能"""
    print("\n测试本地文件转换...")
    
    try:
        # 导入转换器
        from html_to_pdf_pages import PagedHTMLToPDFConverter
        
        # 创建测试文件
        test_file = create_test_html()
        file_url = f"file:///{os.path.abspath(test_file).replace(os.sep, '/')}"
        
        print(f"测试URL: {file_url}")
        
        # 创建转换器
        converter = PagedHTMLToPDFConverter()
        
        # 执行转换
        output_path = converter.process_paged_url(
            url=file_url,
            output_dir="./test_output",
            custom_filename="test_paged_conversion",
            keep_temp_files=True  # 保留临时文件以便查看
        )
        
        print(f"✅ 转换成功！输出文件: {output_path}")
        
        # 检查文件是否存在
        if os.path.exists(output_path):
            file_size = os.path.getsize(output_path)
            print(f"✅ PDF文件大小: {file_size} 字节")
            return True
        else:
            print("❌ 输出文件不存在")
            return False
        
    except Exception as e:
        print(f"❌ 转换测试失败: {str(e)}")
        return False


def main():
    """运行所有测试"""
    print("分页HTML转PDF功能测试")
    print("=" * 50)
    
    tests = [
        ("页面提取功能", test_page_extraction),
        ("本地文件转换", test_conversion_with_file),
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
        print("\n您可以使用以下命令运行主程序:")
        print("python html_to_pdf_pages.py")
        print("\n测试文件已生成在 ./test_files/ 目录")
        print("输出PDF在 ./test_output/ 目录")
    else:
        print("⚠️ 某些测试失败，请检查错误信息。")
    
    print(f"\n注意：测试需要安装wkhtmltopdf工具")
    print("如果转换失败，请确保已正确安装wkhtmltopdf")


if __name__ == "__main__":
    main()
