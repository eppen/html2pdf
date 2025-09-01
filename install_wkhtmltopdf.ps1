# HTML转PDF工具 - wkhtmltopdf自动安装脚本

Write-Host "========================================" -ForegroundColor Green
Write-Host "HTML转PDF工具 - wkhtmltopdf自动安装" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""

# 检查是否已安装
Write-Host "检查wkhtmltopdf是否已安装..." -ForegroundColor Yellow
$wkhtmltopdfPath = Get-Command wkhtmltopdf -ErrorAction SilentlyContinue

if ($wkhtmltopdfPath) {
    Write-Host "✅ wkhtmltopdf已安装在: $($wkhtmltopdfPath.Source)" -ForegroundColor Green
    & wkhtmltopdf --version
    Write-Host ""
    Write-Host "安装完成！您现在可以运行HTML转PDF程序了。" -ForegroundColor Green
    exit 0
}

Write-Host "❌ wkhtmltopdf未安装，开始自动安装..." -ForegroundColor Red
Write-Host ""

# 检查系统架构
$arch = if ([Environment]::Is64BitOperatingSystem) { "64" } else { "32" }
Write-Host "检测到系统架构: ${arch}位" -ForegroundColor Cyan

# 下载URL
$downloadUrl = "https://github.com/wkhtmltopdf/packaging/releases/download/0.12.6-1/wkhtmltox-0.12.6-1.msvc2015-win${arch}.exe"
$fileName = "wkhtmltox-installer.exe"
$downloadPath = Join-Path $env:TEMP $fileName

Write-Host "下载地址: $downloadUrl" -ForegroundColor Cyan
Write-Host "下载到: $downloadPath" -ForegroundColor Cyan
Write-Host ""

try {
    # 下载安装程序
    Write-Host "正在下载wkhtmltopdf安装程序..." -ForegroundColor Yellow
    $webClient = New-Object System.Net.WebClient
    $webClient.DownloadFile($downloadUrl, $downloadPath)
    Write-Host "✅ 下载完成" -ForegroundColor Green
    
    # 运行安装程序
    Write-Host "正在运行安装程序..." -ForegroundColor Yellow
    Write-Host "请在安装程序窗口中点击'下一步'完成安装" -ForegroundColor Cyan
    
    $process = Start-Process -FilePath $downloadPath -Wait -PassThru
    
    if ($process.ExitCode -eq 0) {
        Write-Host "✅ 安装完成" -ForegroundColor Green
        
        # 清理下载文件
        Remove-Item $downloadPath -Force -ErrorAction SilentlyContinue
        
        # 验证安装
        Write-Host "验证安装..." -ForegroundColor Yellow
        $env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User")
        
        $wkhtmltopdfPath = Get-Command wkhtmltopdf -ErrorAction SilentlyContinue
        if ($wkhtmltopdfPath) {
            Write-Host "✅ wkhtmltopdf安装成功！" -ForegroundColor Green
            & wkhtmltopdf --version
        } else {
            Write-Host "⚠️ 安装完成，但可能需要重启PowerShell或重新打开命令提示符" -ForegroundColor Yellow
        }
    } else {
        Write-Host "❌ 安装失败，退出代码: $($process.ExitCode)" -ForegroundColor Red
    }
    
} catch {
    Write-Host "❌ 安装过程中出现错误: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host ""
    Write-Host "请手动安装wkhtmltopdf:" -ForegroundColor Yellow
    Write-Host "1. 访问: https://wkhtmltopdf.org/downloads.html" -ForegroundColor Cyan
    Write-Host "2. 下载Windows版本" -ForegroundColor Cyan
    Write-Host "3. 运行安装程序" -ForegroundColor Cyan
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "脚本执行完成" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green

# 暂停以便用户查看结果
Read-Host "按Enter键退出"
