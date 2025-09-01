# HTML转PDF工具

这是一个Python程序，可以将网页HTML内容转换为PDF文件。程序会从用户输入的URL读取HTML内容，然后生成对应的PDF文件。

## 功能特性

- 🌐 支持从任意URL读取HTML内容
- 📄 将HTML内容转换为高质量PDF文件
- 🎨 支持自定义PDF页面设置（A4格式，边距等）
- 📁 支持自定义输出目录和文件名
- 🔄 支持批量转换多个网页
- ⚡ 自动处理字符编码问题
- 🛡️ 包含错误处理和用户友好的提示

## 安装要求

### 1. Python环境
确保您的系统已安装Python 3.6或更高版本。

### 2. 安装wkhtmltopdf
这个程序依赖于wkhtmltopdf工具，需要单独安装：

**Windows:**
1. 访问 https://wkhtmltopdf.org/downloads.html
2. 下载Windows版本的安装包
3. 运行安装程序，安装到默认目录
4. 确保wkhtmltopdf.exe在系统PATH中

**macOS:**
```bash
brew install wkhtmltopdf
```

**Ubuntu/Debian:**
```bash
sudo apt-get install wkhtmltopdf
```

### 3. 安装Python依赖包
```bash
pip install -r requirements.txt
```

或者手动安装：
```bash
pip install requests pdfkit
```

## 使用方法

### 1. 运行程序
```bash
python html_to_pdf.py
```

### 2. 按照提示操作
1. 输入要转换的网页URL
2. 选择PDF保存目录（可选，默认为./pdfs）
3. 输入自定义文件名（可选，程序会自动生成）
4. 等待转换完成

### 3. 示例使用
```
请输入要转换的网页URL (输入 'quit' 退出):
URL: https://www.example.com

请输入PDF保存目录 (直接回车使用默认目录 './pdfs'):
目录: 

请输入PDF文件名 (直接回车使用自动生成的文件名):
文件名: example_page

开始处理URL: https://www.example.com
正在获取页面内容: https://www.example.com
正在转换为PDF: ./pdfs/example_page.pdf
✅ 转换成功！
📁 PDF文件保存位置: D:\DevelopFolder\Dev2025\html2pdf\pdfs\example_page.pdf
```

## 配置选项

程序使用以下默认PDF设置：
- 页面大小：A4
- 边距：0.75英寸（上下左右）
- 编码：UTF-8
- 自动处理加载错误

您可以修改`html_to_pdf.py`文件中的`default_options`字典来调整这些设置。

## 注意事项

1. **网络连接**：确保您的网络连接正常，程序需要访问互联网获取网页内容
2. **网页兼容性**：某些使用大量JavaScript的动态网页可能无法完美转换
3. **文件权限**：确保程序有权限在指定目录创建文件
4. **URL格式**：请输入完整的URL，包括http://或https://前缀

## 故障排除

### 常见错误及解决方法

1. **"wkhtmltopdf not found"错误**
   - 确保wkhtmltopdf已正确安装并在系统PATH中

2. **"获取页面失败"错误**
   - 检查网络连接
   - 确认URL是否正确且可访问

3. **"PDF转换失败"错误**
   - 检查输出目录是否存在且有写入权限
   - 确认wkhtmltopdf工具是否正常工作

4. **乱码问题**
   - 程序已自动处理大部分编码问题
   - 如仍有问题，可在代码中调整编码设置

## 许可证

此项目采用MIT许可证。您可以自由使用、修改和分发此代码。

## 贡献

欢迎提交问题报告和功能请求！如果您想要贡献代码，请随时提交Pull Request。
