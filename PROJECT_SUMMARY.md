# HTML分页转PDF工具 - 完整解决方案

## 项目概述

这是一个专门处理分页HTML结构网页的PDF转换工具。程序能够：

1. 🌐 使用Selenium浏览器获取完整网页内容
2. 🔍 自动识别page-container下的各个页面div
3. 📄 为每个页面单独生成HTML和PDF文件
4. 📚 将所有页面PDF合并为一个完整文档
5. 🗂️ 可选保留临时文件用于调试

## 项目结构

```
html2pdf/
├── html_to_pdf_pages.py          # 主程序 - 分页HTML转PDF
├── html_to_pdf_selenium.py       # Selenium版本的HTML转PDF
├── html_to_pdf_reportlab.py      # ReportLab版本的HTML转PDF
├── simple_test.py                # 简单功能测试
├── test_pages.py                 # 分页功能测试
├── demo.py                       # 演示程序
├── requirements.txt              # 依赖包列表
├── install_wkhtmltopdf.ps1       # wkhtmltopdf自动安装脚本
├── setup.bat                     # Windows环境配置脚本
└── README.md                     # 说明文档
```

## 安装依赖

### 1. Python包依赖

```bash
pip install -r requirements.txt
```

或手动安装：
```bash
pip install requests selenium webdriver-manager beautifulsoup4 pdfkit PyPDF2
```

### 2. 系统依赖

**wkhtmltopdf**: 
- Windows: 运行 `install_wkhtmltopdf.ps1` 或从官网下载
- 官网: https://wkhtmltopdf.org/downloads.html

**Chrome浏览器**: Selenium需要Chrome浏览器（webdriver-manager会自动下载chromedriver）

## 使用方法

### 主程序使用

```bash
python html_to_pdf_pages.py
```

按提示输入：
1. 网页URL（支持http/https/file协议）
2. PDF保存目录（默认./pdfs）
3. 自定义文件名（可选）
4. 是否保留临时文件

### 演示程序

```bash
python demo.py
```

### 功能测试

```bash
python simple_test.py    # 基础功能测试
python test_pages.py     # 完整功能测试
```

## 支持的网页结构

程序支持以下HTML结构模式：

### 标准结构
```html
<div id="page-container">
    <div id="p1" class="pf" data-page-no="1">第一页内容</div>
    <div id="p2" class="pf" data-page-no="2">第二页内容</div>
    <div id="p3" class="pf" data-page-no="3">第三页内容</div>
    <!-- 更多页面... -->
</div>
```

### 识别方法

程序会依次尝试以下方法识别页面：

1. **data-page-no属性**: `<div data-page-no="1">`
2. **ID模式**: `<div id="p1">`, `<div id="p2">`, ...
3. **Class模式**: 包含"page"或"pf"的class
4. **直接子元素**: page-container下的所有直接div

## 核心功能特性

### 🎯 智能页面识别
- 自动识别多种页面div命名模式
- 支持灵活的HTML结构

### 🎨 样式保持
- 保留原网页的CSS样式
- 每个页面生成独立的HTML文件

### 📁 文件管理
- 临时文件分类管理（HTML和PDF）
- 可选择保留或自动清理临时文件
- 自动生成有意义的文件名

### 🔧 浏览器模拟
- 使用Selenium模拟真实浏览器
- 支持动态内容加载
- 处理JavaScript渲染的页面

### 📚 PDF处理
- 高质量PDF生成
- 自动合并多个PDF文件
- 支持A4页面格式和自定义边距

## 输出文件结构

```
输出目录/
├── final_document.pdf              # 最终合并的PDF文件
└── temp/                          # 临时文件目录（可选保留）
    ├── page_001.html              # 第1页HTML
    ├── page_001.pdf               # 第1页PDF
    ├── page_002.html              # 第2页HTML
    ├── page_002.pdf               # 第2页PDF
    └── ...
```

## 配置选项

### PDF生成选项
```python
options = {
    'page-size': 'A4',
    'margin-top': '0.5in',
    'margin-right': '0.5in', 
    'margin-bottom': '0.5in',
    'margin-left': '0.5in',
    'encoding': "UTF-8",
    'no-outline': None,
    'enable-local-file-access': None,
    'load-error-handling': 'ignore',
    'load-media-error-handling': 'ignore',
    'disable-smart-shrinking': None,
    'print-media-type': None
}
```

### Selenium选项
```python
chrome_options = Options()
chrome_options.add_argument('--headless')              # 无头模式
chrome_options.add_argument('--no-sandbox')
chrome_options.add_argument('--disable-dev-shm-usage')
chrome_options.add_argument('--disable-gpu')
chrome_options.add_argument('--window-size=1920,1080')
```

## 故障排除

### 常见问题

1. **"wkhtmltopdf not found"**
   ```bash
   # Windows
   powershell -ExecutionPolicy Bypass -File install_wkhtmltopdf.ps1
   ```

2. **"Chrome driver not found"**
   - 程序会自动下载chromedriver
   - 确保网络连接正常

3. **"未找到page-container"**
   - 检查网页是否包含分页结构
   - 尝试查看网页源代码确认结构

4. **PDF生成失败**
   - 检查临时HTML文件是否正确生成
   - 确认wkhtmltopdf工具是否正常工作

### 调试技巧

1. **保留临时文件**: 选择保留临时文件来查看每页的HTML内容
2. **检查页面识别**: 查看程序输出的页面识别信息
3. **测试单页**: 使用简单的HTML测试PDF生成功能

## 使用示例

### 示例1: 处理文档网站
```python
from html_to_pdf_pages import PagedHTMLToPDFConverter

converter = PagedHTMLToPDFConverter()
output_path = converter.process_paged_url(
    url="https://example.com/document",
    output_dir="./output",
    custom_filename="document_2024",
    keep_temp_files=True
)
```

### 示例2: 批量处理
```python
urls = [
    "https://example.com/doc1",
    "https://example.com/doc2",
    "https://example.com/doc3"
]

converter = PagedHTMLToPDFConverter()
for i, url in enumerate(urls):
    try:
        output_path = converter.process_paged_url(
            url=url,
            output_dir="./batch_output",
            custom_filename=f"batch_doc_{i+1}"
        )
        print(f"✅ 完成: {output_path}")
    except Exception as e:
        print(f"❌ 失败 {url}: {e}")
```

## 许可证

MIT许可证 - 详见LICENSE文件

## 贡献

欢迎提交Issue和Pull Request！

## 更新日志

### v1.0 (2025-01-09)
- ✅ 基础HTML转PDF功能
- ✅ Selenium浏览器集成
- ✅ 分页结构识别
- ✅ PDF合并功能
- ✅ 临时文件管理
- ✅ 多种页面识别模式

## 技术栈

- **Python 3.6+**
- **Selenium**: 浏览器自动化
- **BeautifulSoup4**: HTML解析
- **pdfkit**: PDF生成
- **PyPDF2**: PDF合并
- **webdriver-manager**: 自动管理浏览器驱动
- **wkhtmltopdf**: PDF渲染引擎
