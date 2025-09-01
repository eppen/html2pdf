@echo off
echo ========================================
echo HTML转PDF工具 - 环境配置脚本
echo ========================================
echo.

echo 1. 安装Python依赖包...
pip install requests pdfkit
echo.

echo 2. 检查wkhtmltopdf是否已安装...
where wkhtmltopdf >nul 2>&1
if %errorlevel% == 0 (
    echo ? wkhtmltopdf 已安装
    wkhtmltopdf --version
) else (
    echo ? wkhtmltopdf 未安装
    echo.
    echo 请按照以下步骤安装wkhtmltopdf:
    echo 1. 访问: https://wkhtmltopdf.org/downloads.html
    echo 2. 下载Windows版本 ^(推荐64位版本^)
    echo 3. 运行安装程序，选择默认安装路径
    echo 4. 安装完成后重新运行此脚本验证
    echo.
    pause
    exit /b 1
)

echo.
echo 3. 测试环境配置...
python -c "import requests, pdfkit; print('? Python包导入成功')"

echo.
echo ========================================
echo 环境配置完成！您现在可以运行程序了：
echo python html_to_pdf.py
echo 或
echo python simple_html_to_pdf.py
echo ========================================
pause
