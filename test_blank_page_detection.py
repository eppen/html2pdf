#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试空白页检测功能
"""

from bs4 import BeautifulSoup
from html_to_pdf_pages import PagedHTMLToPDFConverter

def test_blank_page_detection():
    """测试空白页检测功能"""
    converter = PagedHTMLToPDFConverter()
    
    # 测试用例
    test_cases = [
        # 空白页面
        ("<div></div>", True, "完全空的div"),
        ("<div>   </div>", True, "只有空格的div"),
        ("<div>\n\t\r</div>", True, "只有换行符和制表符的div"),
        ("<div>loading...</div>", True, "loading占位符"),
        ("<div>加载中...</div>", True, "中文加载占位符"),
        ("<div>empty</div>", True, "empty占位符"),
        ("<div>短文本</div>", True, "短文本(少于10字符)"),
        
        # 有内容的页面
        ("<div>这是一个包含足够内容的页面，应该不被认为是空白页</div>", False, "足够长的文本"),
        ("<div><img src='test.jpg' alt='图片'></div>", False, "包含图片"),
        ("<div><table><tr><td>表格内容</td></tr></table></div>", False, "包含表格"),
        ("<div><form><input type='text'></form></div>", False, "包含表单"),
        ("<div><p>段落内容</p><p>更多内容</p></div>", False, "多段落内容"),
        ("<div><svg><circle r='10'></circle></svg></div>", False, "包含SVG"),
    ]
    
    print("测试空白页检测功能:")
    print("=" * 50)
    
    passed = 0
    failed = 0
    
    for html, expected, description in test_cases:
        try:
            soup = BeautifulSoup(html, 'html.parser')
            div = soup.find('div')
            result = converter._is_blank_page(div)
            
            if result == expected:
                status = "✅ PASS"
                passed += 1
            else:
                status = "❌ FAIL"
                failed += 1
                
            print(f"{status} {description}")
            print(f"    HTML: {html}")
            print(f"    期望: {'空白页' if expected else '有内容'}, 实际: {'空白页' if result else '有内容'}")
            print()
            
        except Exception as e:
            print(f"❌ ERROR {description}: {str(e)}")
            failed += 1
            print()
    
    print("=" * 50)
    print(f"测试结果: {passed} 通过, {failed} 失败")
    
    return failed == 0

if __name__ == "__main__":
    test_blank_page_detection()
