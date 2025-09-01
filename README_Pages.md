# 分页HTML转PDF工具使用说明

## 功能特性

✅ **服务器端资源保持**: 使用base标签确保图片、CSS等资源路径正确  
✅ **智能页面识别**: 自动识别page-container下的各个页面div  
✅ **完整样式保留**: 保持原始HTML的所有CSS样式和布局  
✅ **浏览器渲染**: 使用Selenium获取完整渲染后的页面内容  
✅ **分页转换**: 每个页面单独转换为PDF后合并  
✅ **临时文件管理**: 可选择保留临时HTML和PDF文件用于调试  

## 工作原理

1. **页面获取**: 使用Selenium浏览器访问目标URL，等待页面完全加载
2. **内容解析**: 查找`page-container`div，识别其下的各个页面div
3. **页面处理**: 为每个页面创建专门的HTML文件：
   - 添加base标签指向原始服务器URL
   - 通过CSS隐藏其他页面，只显示当前页面
   - 保持完整的head内容（CSS、meta等）
4. **PDF生成**: 使用wkhtmltopdf将每个页面HTML转换为PDF
5. **文件合并**: 使用PyPDF2将所有页面PDF合并为最终文件

## 页面识别规则

程序按以下优先级识别页面div：

1. **data-page-no属性**: 查找具有`data-page-no`属性的div
2. **ID模式**: 查找id为`p1`, `p2`, `p3`...的div
3. **class模式**: 查找class包含"page"或"pf"的div
4. **直接子元素**: 获取page-container下的所有直接子div

## 安装要求

### 1. Python依赖包
```bash
pip install selenium webdriver-manager beautifulsoup4 pdfkit PyPDF2 requests
```

### 2. wkhtmltopdf工具
- Windows: 下载安装包 https://wkhtmltopdf.org/downloads.html
- 或运行自动安装脚本: `powershell -ExecutionPolicy Bypass -File install_wkhtmltopdf.ps1`

### 3. Chrome浏览器
- Selenium会自动下载和管理ChromeDriver

## 使用方法

### 基本使用
```bash
python html_to_pdf_pages.py
```

按提示输入：
- 网页URL
- 输出目录（可选）
- 自定义文件名（可选）
- 是否保留临时文件（可选）

### 编程接口
```python
from html_to_pdf_pages import PagedHTMLToPDFConverter

converter = PagedHTMLToPDFConverter()

# 转换分页HTML为PDF
output_path = converter.process_paged_url(
    url="https://example.com/document",
    output_dir="./output",
    custom_filename="my_document",
    keep_temp_files=True  # 保留临时文件用于调试
)

print(f"PDF生成完成: {output_path}")
```

## 支持的HTML结构

### 标准结构
```html
<!DOCTYPE html>
<html>
<head>
    <title>文档标题</title>
    <style>/* 样式 */</style>
    <link rel="stylesheet" href="./styles/custom.css">
</head>
<body>
    <div id="page-container">
        <div id="p1" class="pf" data-page-no="1">
            <!-- 第一页内容 -->
        </div>
        <div id="p2" class="pf" data-page-no="2">
            <!-- 第二页内容 -->
        </div>
        <!-- 更多页面... -->
    </div>
</body>
</html>
```

### 资源路径处理
- **相对路径**: `./images/logo.png` → 自动转换为绝对路径
- **绝对路径**: `https://example.com/image.jpg` → 保持不变
- **CSS文件**: `./styles/main.css` → 通过base标签正确加载
- **JavaScript**: 由Selenium执行，动态内容被捕获

## 输出文件结构

```
output_dir/
├── final_document.pdf          # 最终合并的PDF文件
└── temp/                       # 临时文件目录（可选保留）
    ├── page_001.html          # 第1页HTML
    ├── page_001.pdf           # 第1页PDF
    ├── page_002.html          # 第2页HTML
    ├── page_002.pdf           # 第2页PDF
    └── ...
```

## 高级配置

### PDF生成选项
可以修改`convert_page_to_pdf`方法中的options参数：

```python
options = {
    'page-size': 'A4',           # 页面大小
    'margin-top': '0.5in',       # 上边距
    'margin-right': '0.5in',     # 右边距
    'margin-bottom': '0.5in',    # 下边距
    'margin-left': '0.5in',      # 左边距
    'encoding': "UTF-8",         # 编码
    'no-outline': None,          # 不生成书签
    'enable-local-file-access': None,  # 允许本地文件访问
    'disable-smart-shrinking': None,   # 禁用智能缩放
    'print-media-type': None     # 使用打印媒体类型
}
```

### Selenium配置
可以修改`init_selenium`方法中的Chrome选项：

```python
chrome_options.add_argument('--headless')              # 无头模式
chrome_options.add_argument('--window-size=1920,1080') # 窗口大小
chrome_options.add_argument('--disable-gpu')           # 禁用GPU
chrome_options.add_argument('--no-sandbox')            # 禁用沙箱
```

## 故障排除

### 常见问题

1. **"wkhtmltopdf not found"**
   - 确保wkhtmltopdf已安装并在PATH中
   - 运行 `wkhtmltopdf --version` 验证安装

2. **"Selenium初始化失败"**
   - 确保Chrome浏览器已安装
   - 检查网络连接（需要下载ChromeDriver）

3. **"未找到页面容器"**
   - 检查HTML结构是否包含`page-container`
   - 确认页面已完全加载

4. **图片或样式丢失**
   - 检查原始网页的资源路径
   - 确认base标签是否正确添加
   - 验证服务器是否允许访问资源

5. **PDF质量问题**
   - 调整wkhtmltopdf的DPI设置
   - 修改页面大小和边距
   - 检查原始HTML的CSS样式

### 调试技巧

1. **保留临时文件**: 设置`keep_temp_files=True`查看生成的HTML
2. **检查HTML**: 在浏览器中打开临时HTML文件验证渲染效果
3. **分步测试**: 使用测试脚本逐步验证各个功能
4. **日志输出**: 程序会输出详细的处理日志

## 性能优化

1. **减少等待时间**: 根据网页加载速度调整`time.sleep(3)`
2. **批量处理**: 一次性处理多个相似页面时重用Selenium实例
3. **并行转换**: 可以并行生成多个页面的PDF（需要修改代码）
4. **缓存机制**: 对于重复访问的页面可以实现缓存

## 测试验证

运行包含的测试脚本验证功能：

```bash
# 测试基本页面解析功能
python test_pages.py

# 测试服务器端HTML处理
python test_server_parsing.py
```

## 更新日志

### v2.0 - 服务器端资源保持
- ✅ 添加base标签支持
- ✅ 保持原始HTML结构
- ✅ 改进页面隐藏机制
- ✅ 支持相对路径资源

### v1.0 - 基础功能
- ✅ 页面识别和分割
- ✅ PDF生成和合并
- ✅ Selenium浏览器支持

## 技术支持

如有问题或需要改进，请检查：
1. 依赖包是否正确安装
2. wkhtmltopdf是否正常工作
3. 目标网页结构是否符合要求
4. 网络连接是否正常
