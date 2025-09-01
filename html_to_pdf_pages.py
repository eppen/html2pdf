#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
HTML分页转PDF工具 - 处理page-container结构的网页
每个页面div单独转换为PDF，最后合并
"""

import os
import time
import requests
from datetime import datetime
from urllib.parse import urlparse
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
import pdfkit
from PyPDF2 import PdfMerger, PdfReader, PdfWriter
import re


class PagedHTMLToPDFConverter:
    """分页HTML转PDF转换器"""
    
    def __init__(self):
        """初始化转换器"""
        self.driver = None
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        
    def init_selenium(self, headless=True):
        """初始化Selenium浏览器"""
        try:
            chrome_options = Options()
            if headless:
                chrome_options.add_argument('--headless')
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument('--disable-gpu')
            chrome_options.add_argument('--window-size=1920,1080')
            chrome_options.add_argument('--disable-web-security')
            chrome_options.add_argument('--allow-running-insecure-content')
            
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            print("✅ Selenium浏览器初始化成功")
            return True
        except Exception as e:
            print(f"❌ Selenium初始化失败: {str(e)}")
            return False
    
    def close_selenium(self):
        """关闭Selenium浏览器"""
        if self.driver:
            self.driver.quit()
            self.driver = None
    
    def validate_url(self, url):
        """验证URL是否有效"""
        try:
            result = urlparse(url)
            # 支持http, https, file协议
            valid_schemes = ['http', 'https', 'file']
            if result.scheme in valid_schemes:
                if result.scheme == 'file':
                    return True  # file协议不需要netloc
                else:
                    return bool(result.netloc)  # http/https需要netloc
            return False
        except:
            return False
    
    def get_page_content(self, url, target_page_number=None):
        """使用Selenium获取完整页面内容，先完整滚动页面加载所有内容"""
        try:
            print(f"正在获取页面内容: {url}")
            
            if not self.driver:
                if not self.init_selenium():
                    raise Exception("无法初始化浏览器")
            
            # 访问页面
            self.driver.get(url)
            
            # 等待页面加载完成
            WebDriverWait(self.driver, 30).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            
            # 额外等待确保动态内容加载
            time.sleep(3)
            
            # 完整滚动页面以触发所有动态内容加载
            print("开始完整滚动页面以加载所有动态内容...")
            self._full_page_scroll()
            
            # 如果指定了目标页面号，滚动到该页面附近
            if target_page_number is not None:
                self._scroll_to_page(target_page_number)
            
            # 获取页面HTML
            page_source = self.driver.page_source
            
            return page_source
            
        except Exception as e:
            raise Exception(f"获取页面失败: {str(e)}")
    
    def _full_page_scroll(self):
        """完整滚动页面以确保所有动态内容加载"""
        try:
            print("正在执行完整页面滚动以加载所有内容...")
            
            # 首先滚动到页面顶部
            self.driver.execute_script("window.scrollTo(0, 0);")
            time.sleep(1)
            
            # 获取页面总高度
            last_height = self.driver.execute_script("return document.body.scrollHeight")
            scroll_step = 500  # 每次滚动的像素数
            current_position = 0
            
            print(f"页面初始高度: {last_height}px")
            
            # 分步滚动到页面底部
            while current_position < last_height:
                # 滚动一步
                current_position += scroll_step
                self.driver.execute_script(f"window.scrollTo(0, {current_position});")
                
                # 等待内容加载
                time.sleep(0.5)
                
                # 触发可能的加载事件
                self._trigger_scroll_events()
                
                # 检查页面高度是否发生变化（新内容加载）
                new_height = self.driver.execute_script("return document.body.scrollHeight")
                if new_height > last_height:
                    print(f"检测到新内容加载，页面高度: {last_height}px -> {new_height}px")
                    last_height = new_height
                
                # 如果已经到达底部，再检查是否有新内容
                if current_position >= last_height:
                    # 等待一下看是否有更多内容加载
                    time.sleep(2)
                    final_height = self.driver.execute_script("return document.body.scrollHeight")
                    if final_height > last_height:
                        last_height = final_height
                        print(f"底部检测到更多内容，继续滚动... 新高度: {final_height}px")
                    else:
                        break
            
            print(f"✅ 完整滚动完成，最终页面高度: {last_height}px")
            
            # 最后滚动到顶部，为后续处理做准备
            self.driver.execute_script("window.scrollTo(0, 0);")
            time.sleep(2)
            
            # 触发最终的加载事件
            self._trigger_final_loading_events()
            
        except Exception as e:
            print(f"⚠️ 完整页面滚动时出错: {str(e)}")
    
    def _trigger_scroll_events(self):
        """触发滚动相关的加载事件"""
        try:
            self.driver.execute_script("""
                // 触发scroll事件
                window.dispatchEvent(new Event('scroll'));
                
                // 触发resize事件
                window.dispatchEvent(new Event('resize'));
                
                // 触发可能的IntersectionObserver
                if (window.IntersectionObserver) {
                    var event = new CustomEvent('intersect');
                    document.dispatchEvent(event);
                }
                
                // 检查是否有懒加载图片
                var lazyImages = document.querySelectorAll('img[data-src], img[loading="lazy"]');
                lazyImages.forEach(function(img) {
                    if (img.dataset.src) {
                        img.src = img.dataset.src;
                        img.removeAttribute('data-src');
                    }
                });
            """)
        except Exception as e:
            print(f"⚠️ 触发滚动事件时出错: {str(e)}")
    
    def _trigger_final_loading_events(self):
        """触发最终的加载事件，确保所有内容都已加载"""
        try:
            print("触发最终加载事件...")
            
            self.driver.execute_script("""
                // 1. 强制显示所有隐藏的页面元素
                var pageElements = document.querySelectorAll('#page-container > div[data-page-no]');
                pageElements.forEach(function(element) {
                    // 临时显示元素以触发加载
                    var originalDisplay = element.style.display;
                    element.style.display = 'block';
                    element.style.visibility = 'visible';
                    
                    // 触发click事件（有些页面需要点击才加载）
                    try {
                        element.click();
                    } catch(e) {}
                    
                    // 为子元素添加opened类
                    var childDivs = element.querySelectorAll('div.pf');
                    childDivs.forEach(function(div) {
                        div.classList.add('opened', 'loaded', 'active');
                    });
                    
                    // 恢复原始显示状态
                    element.style.display = originalDisplay;
                });
                
                // 2. 触发所有可能的加载事件
                window.dispatchEvent(new Event('load'));
                window.dispatchEvent(new Event('DOMContentLoaded'));
                window.dispatchEvent(new Event('scroll'));
                window.dispatchEvent(new Event('resize'));
                
                // 3. 处理懒加载内容
                var allImages = document.querySelectorAll('img');
                allImages.forEach(function(img) {
                    if (img.dataset.src) {
                        img.src = img.dataset.src;
                    }
                    if (img.dataset.lazySrc) {
                        img.src = img.dataset.lazySrc;
                    }
                });
                
                return true;
            """)
            
            print("✅ 最终加载事件触发完成")
            
        except Exception as e:
            print(f"⚠️ 触发最终加载事件时出错: {str(e)}")
    
    def _scroll_to_page(self, page_number, page_data_no=None):
        """滚动到指定页面号附近"""
        try:
            print(f"正在滚动到页面 {page_number} (data-page-no: {page_data_no}) 附近...")
            
            # 首先等待页面完全加载
            self._wait_for_page_ready()
            
            # 尝试多种方式找到目标页面元素
            target_selectors = []
            
            # 如果有data-page-no值，优先使用它
            if page_data_no is not None:
                target_selectors.extend([
                    f"div[data-page-no='{page_data_no}']",
                    f"#page-container div[data-page-no='{page_data_no}']"
                ])
            
            # 添加其他可能的选择器
            target_selectors.extend([
                f"#p{page_number}",                    # 通过id (p1, p2, p3...)
                f"div[id='p{page_number}']",          # 更明确的id选择器
                f"#page-container > div:nth-child({page_number})"  # 通过子元素位置
            ])
            
            target_element = None
            
            # 首先等待页面容器加载
            try:
                WebDriverWait(self.driver, 15).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "#page-container"))
                )
                print("✅ 找到page-container")
            except:
                # 如果没有page-container，尝试其他容器
                try:
                    WebDriverWait(self.driver, 5).until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, "div[class*='page']"))
                    )
                    print("✅ 找到页面容器")
                except:
                    print("⚠️ 未找到页面容器，将使用通用滚动方式")
            
            # 尝试找到目标页面元素
            for selector in target_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    if elements:
                        target_element = elements[0]
                        print(f"✅ 找到目标页面元素: {selector}")
                        break
                except Exception as e:
                    print(f"⚠️ 选择器 {selector} 失败: {str(e)}")
                    continue
            
            if target_element:
                # 滚动到目标元素
                try:
                    # 先滚动到元素上方一点，然后再滚动到元素位置
                    self.driver.execute_script("""
                        var element = arguments[0];
                        var elementRect = element.getBoundingClientRect();
                        var absoluteElementTop = elementRect.top + window.pageYOffset;
                        var middle = absoluteElementTop - (window.innerHeight / 2);
                        window.scrollTo(0, middle);
                    """, target_element)
                    
                    # 等待滚动完成
                    time.sleep(2)
                    
                    # 再次精确滚动到元素
                    self.driver.execute_script("""
                        arguments[0].scrollIntoView({
                            behavior: 'smooth',
                            block: 'center',
                            inline: 'nearest'
                        });
                    """, target_element)
                    
                    # 等待滚动完成
                    time.sleep(3)
                    
                    # 触发可能的懒加载事件和数据加载
                    self._trigger_content_loading(target_element)
                    
                    # 获取元素位置信息
                    element_location = target_element.location
                    element_size = target_element.size
                    print(f"✅ 已滚动到页面 {page_number} (位置: {element_location})")
                    
                    # 等待内容加载完成
                    self._wait_for_content_loaded(target_element)
                    
                except Exception as e:
                    print(f"⚠️ 滚动到元素时出错: {str(e)}")
                    # 回退到估算位置滚动
                    self._scroll_to_estimated_position(page_number)
            else:
                print(f"⚠️ 未找到页面 {page_number} 的元素，使用估算位置滚动")
                # 如果找不到特定元素，使用估算的滚动位置
                self._scroll_to_estimated_position(page_number)
                
        except Exception as e:
            print(f"⚠️ 滚动操作出错: {str(e)}")
            # 不抛出异常，因为滚动失败不应该阻止整个转换过程
    
    def _wait_for_page_ready(self):
        """等待页面完全准备就绪"""
        try:
            # 等待document.readyState为complete
            WebDriverWait(self.driver, 30).until(
                lambda driver: driver.execute_script("return document.readyState") == "complete"
            )
            
            # 等待jQuery（如果存在）完成加载
            try:
                WebDriverWait(self.driver, 5).until(
                    lambda driver: driver.execute_script("return typeof jQuery === 'undefined' || jQuery.active === 0")
                )
            except:
                pass  # 页面可能不使用jQuery
            
            print("✅ 页面已完全加载")
            
        except Exception as e:
            print(f"⚠️ 等待页面加载时出现异常: {str(e)}")
    
    def _trigger_lazy_loading(self):
        """触发懒加载内容"""
        try:
            # 触发图片懒加载
            self.driver.execute_script("""
                // 触发所有带有data-src的图片加载
                var images = document.querySelectorAll('img[data-src]');
                images.forEach(function(img) {
                    if (img.dataset.src) {
                        img.src = img.dataset.src;
                        img.removeAttribute('data-src');
                    }
                });
                
                // 触发所有带有data-lazy的元素
                var lazyElements = document.querySelectorAll('[data-lazy]');
                lazyElements.forEach(function(element) {
                    element.classList.add('loaded');
                });
                
                // 触发resize和scroll事件
                window.dispatchEvent(new Event('resize'));
                window.dispatchEvent(new Event('scroll'));
                
                // 触发可能的IntersectionObserver
                if (window.IntersectionObserver) {
                    var event = new Event('intersect');
                    document.dispatchEvent(event);
                }
            """)
            
            print("✅ 已触发懒加载事件")
            
        except Exception as e:
            print(f"⚠️ 触发懒加载时出错: {str(e)}")
    
    def _trigger_content_loading(self, target_element):
        """触发特定元素的内容加载"""
        try:
            print("正在触发内容加载...")
            
            # 触发各种可能的加载事件
            self.driver.execute_script("""
                var element = arguments[0];
                
                // 1. 触发点击事件（有些页面需要点击才能加载内容）
                try {
                    element.click();
                } catch(e) {}
                
                // 2. 触发focus事件
                try {
                    element.focus();
                } catch(e) {}
                
                // 3. 触发鼠标悬停事件
                var mouseOverEvent = new MouseEvent('mouseover', {
                    view: window,
                    bubbles: true,
                    cancelable: true
                });
                element.dispatchEvent(mouseOverEvent);
                
                // 4. 触发IntersectionObserver相关事件
                var intersectEvent = new CustomEvent('intersect', {
                    detail: { target: element }
                });
                document.dispatchEvent(intersectEvent);
                
                // 5. 如果元素有特定的类，添加'opened'或'active'类
                if (element.classList.contains('pf')) {
                    element.classList.add('opened', 'active', 'loaded');
                }
                
                // 6. 触发子元素的加载
                var childDivs = element.querySelectorAll('div');
                childDivs.forEach(function(div) {
                    if (div.classList.contains('pf')) {
                        div.classList.add('opened', 'active', 'loaded');
                    }
                });
                
                // 7. 强制重新渲染
                element.style.display = 'none';
                element.offsetHeight; // 触发重新计算
                element.style.display = '';
                
                return true;
            """, target_element)
            
            # 额外的通用加载触发
            self._trigger_lazy_loading()
            
            print("✅ 已触发内容加载事件")
            
        except Exception as e:
            print(f"⚠️ 触发内容加载时出错: {str(e)}")
    
    def _wait_for_content_loaded(self, target_element, timeout=10):
        """等待内容完全加载"""
        try:
            print("等待内容加载完成...")
            
            # 等待一段时间让内容加载
            time.sleep(3)
            
            # 检查元素内容是否已加载
            for i in range(timeout):
                try:
                    # 检查元素是否有实际内容
                    content_check = self.driver.execute_script("""
                        var element = arguments[0];
                        
                        // 检查元素是否有文本内容或图片
                        var hasText = element.textContent && element.textContent.trim().length > 0;
                        var hasImages = element.querySelectorAll('img').length > 0;
                        var hasCanvas = element.querySelectorAll('canvas').length > 0;
                        var hasSvg = element.querySelectorAll('svg').length > 0;
                        
                        // 检查元素的高度是否合理
                        var hasHeight = element.offsetHeight > 100;
                        
                        return {
                            hasContent: hasText || hasImages || hasCanvas || hasSvg,
                            hasHeight: hasHeight,
                            textLength: element.textContent ? element.textContent.trim().length : 0,
                            imageCount: element.querySelectorAll('img').length,
                            height: element.offsetHeight
                        };
                    """, target_element)
                    
                    if content_check['hasContent'] and content_check['hasHeight']:
                        print(f"✅ 内容已加载完成 (文本长度: {content_check['textLength']}, 图片数: {content_check['imageCount']}, 高度: {content_check['height']}px)")
                        break
                    else:
                        print(f"⏳ 等待内容加载... ({i+1}/{timeout}) - 内容: {content_check['hasContent']}, 高度: {content_check['height']}px")
                        time.sleep(1)
                        
                except Exception as e:
                    print(f"⚠️ 检查内容时出错: {str(e)}")
                    time.sleep(1)
            
            # 最后再等待一点时间确保稳定
            time.sleep(2)
            print("✅ 内容加载等待完成")
            
        except Exception as e:
            print(f"⚠️ 等待内容加载时出错: {str(e)}")
    
    def _scroll_to_estimated_position(self, page_number):
        """根据页面号估算滚动位置"""
        try:
            # 获取页面总高度
            total_height = self.driver.execute_script("return document.body.scrollHeight")
            viewport_height = self.driver.execute_script("return window.innerHeight")
            
            print(f"页面总高度: {total_height}px, 视口高度: {viewport_height}px")
            
            # 假设页面平均分布，计算目标位置
            # 这里假设有10-50页的内容，根据页面号估算位置
            estimated_page_count = max(10, page_number + 5)  # 至少假设有当前页+5页
            scroll_ratio = (page_number - 1) / estimated_page_count
            target_scroll_y = int(total_height * scroll_ratio)
            
            # 确保不超出页面范围
            max_scroll = total_height - viewport_height
            target_scroll_y = min(target_scroll_y, max_scroll)
            target_scroll_y = max(0, target_scroll_y)
            
            print(f"估算滚动位置: {target_scroll_y}px (页面 {page_number})")
            
            # 平滑滚动到目标位置
            self.driver.execute_script(f"""
                window.scrollTo({{
                    top: {target_scroll_y},
                    behavior: 'smooth'
                }});
            """)
            
            # 等待滚动完成
            time.sleep(2)
            
            # 验证滚动位置
            current_scroll = self.driver.execute_script("return window.pageYOffset")
            print(f"✅ 滚动完成，当前位置: {current_scroll}px")
            
        except Exception as e:
            print(f"⚠️ 估算位置滚动失败: {str(e)}")
    
    def extract_pages_from_html(self, html_content, base_url):
        """从HTML中提取各个页面div，保持服务器端资源路径"""
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # 查找page-container
            page_container = soup.find('div', id='page-container')
            if not page_container:
                # 如果没有找到page-container，尝试查找其他可能的容器
                page_container = soup.find('div', class_=lambda x: x and 'page' in x.lower())
                if not page_container:
                    raise Exception("未找到page-container或类似的页面容器")
            
            print(f"找到页面容器: {page_container.get('id', page_container.get('class', 'unknown'))}")
            
            # 查找所有页面div
            page_divs = []
            
            # 方法1: 查找有data-page-no属性的div
            divs_with_page_no = page_container.find_all('div', attrs={'data-page-no': True})
            if divs_with_page_no:
                page_divs = divs_with_page_no
                print(f"通过data-page-no找到 {len(page_divs)} 个页面")
            else:
                # 方法2: 查找id为p1, p2, p3...的div
                p_divs = page_container.find_all('div', id=re.compile(r'^p\d+$'))
                if p_divs:
                    page_divs = p_divs
                    print(f"通过id模式(p1,p2,p3...)找到 {len(page_divs)} 个页面")
                else:
                    # 方法3: 查找有特定class的div
                    class_divs = page_container.find_all('div', class_=re.compile(r'.*page.*|.*pf.*'))
                    if class_divs:
                        page_divs = class_divs
                        print(f"通过class模式找到 {len(page_divs)} 个页面")
                    else:
                        # 方法4: 获取容器下所有直接子div
                        direct_divs = page_container.find_all('div', recursive=False)
                        if direct_divs:
                            page_divs = direct_divs
                            print(f"获取所有直接子div: {len(page_divs)} 个")
            
            if not page_divs:
                raise Exception("未找到任何页面div")
            
            pages = []
            for i, page_div in enumerate(page_divs, 1):
                page_id = page_div.get('id', f'page_{i}')
                
                # 获取data-page-no属性值，可能是数字、字母或其他值
                data_page_no = page_div.get('data-page-no')
                
                pages.append({
                    'id': page_id,
                    'number': i,  # 顺序号，用于文件命名和处理顺序
                    'data_page_no': data_page_no,  # 原始的page-no值
                    'div_element': page_div,  # 保存原始div元素
                    'base_url': base_url     # 保存基础URL
                })
                print(f"提取页面 {i}: {page_id} (data-page-no: {data_page_no})")
            
            return pages, soup  # 返回页面列表和完整的soup对象
            
        except Exception as e:
            raise Exception(f"提取页面失败: {str(e)}")
    
    def create_page_focused_html(self, original_soup, target_page_div, base_url, page_number=None, data_page_no=None):
        """创建只显示特定页面的完整HTML，保持所有资源路径"""
        try:
            # 注意：滚动逻辑现在在主流程中处理，这里只负责生成HTML
            print(f"创建页面 {page_number} (data-page-no: {data_page_no}) 的HTML...")
            
            # 创建原始HTML的副本
            soup_copy = BeautifulSoup(str(original_soup), 'html.parser')
            
            # 添加base标签以确保资源路径正确
            head = soup_copy.find('head')
            if head:
                # 移除可能存在的base标签
                existing_base = head.find('base')
                if existing_base:
                    existing_base.decompose()
                
                # 添加新的base标签
                base_tag = soup_copy.new_tag('base', href=base_url)
                head.insert(0, base_tag)
            
            # 查找page-container
            page_container = soup_copy.find('div', id='page-container')
            if not page_container:
                page_container = soup_copy.find('div', class_=lambda x: x and 'page' in x.lower())
            
            if page_container:
                # 获取目标页面的标识
                target_page_id = target_page_div.get('id')
                target_data_page_no = target_page_div.get('data-page-no')
                
                # 找到并保留目标页面，隐藏其他页面
                all_page_divs = page_container.find_all('div', recursive=False)
                
                for div in all_page_divs:
                    # 判断是否是目标页面
                    is_target_page = False
                    if target_page_id and div.get('id') == target_page_id:
                        is_target_page = True
                    elif target_data_page_no and div.get('data-page-no') == target_data_page_no:
                        is_target_page = True
                    
                    if not is_target_page:
                        # 隐藏其他页面
                        div['style'] = 'display: none;'
                    else:
                        # 确保目标页面显示，并添加必要的类
                        div['style'] = 'display: block;'
                        
                        # 为当前页面的所有子元素添加必要的类
                        child_divs = div.find_all('div')
                        for child_div in child_divs:
                            current_classes = child_div.get('class', [])
                            if isinstance(current_classes, str):
                                current_classes = current_classes.split()
                            
                            # 添加opened和loaded类
                            for class_name in ['opened', 'loaded', 'active']:
                                if class_name not in current_classes:
                                    current_classes.append(class_name)
                            
                            child_div['class'] = current_classes
                
                # 构建样式选择器
                target_selector = ""
                if target_page_id:
                    target_selector = f"#page-container > div#{target_page_id}"
                elif target_data_page_no:
                    target_selector = f"#page-container > div[data-page-no='{target_data_page_no}']"
                
                # 添加样式确保只显示目标页面
                style_content = f"""
                <style>
                    /* 隐藏除目标页面外的所有页面 */
                    #page-container > div {{
                        display: none !important;
                    }}
                    {target_selector} {{
                        display: block !important;
                        visibility: visible !important;
                    }}
                    /* 确保页面正确显示 */
                    body {{
                        margin: 0;
                        padding: 0;
                    }}
                    {target_selector} {{
                        margin: 0;
                        padding: 20px;
                    }}
                    /* 确保所有内容都显示 */
                    .opened, .loaded, .active {{
                        display: block !important;
                        visibility: visible !important;
                    }}
                    /* 强制显示所有图片和内容 */
                    img {{
                        display: block !important;
                        visibility: visible !important;
                    }}
                    /* 确保pf类的元素显示 */
                    .pf {{
                        display: block !important;
                        visibility: visible !important;
                    }}
                    .pf.opened {{
                        display: block !important;
                        visibility: visible !important;
                    }}
                    /* 强制显示canvas元素 */
                    canvas {{
                        display: block !important;
                        visibility: visible !important;
                    }}
                    /* 强制显示SVG元素 */
                    svg {{
                        display: block !important;
                        visibility: visible !important;
                    }}
                </style>
                """
                
                # 添加样式到head
                head = soup_copy.find('head')
                if head:
                    style_tag = BeautifulSoup(style_content, 'html.parser')
                    head.append(style_tag)
                
                # 添加JavaScript确保内容完全加载和显示
                if head:
                    script_content = f"""
                    <script>
                        // 确保页面内容完全加载和显示
                        document.addEventListener('DOMContentLoaded', function() {{
                            console.log('DOMContentLoaded - 强制显示页面内容');
                            
                            // 1. 强制显示目标页面
                            var targetPage = document.querySelector('{target_selector}');
                            if (targetPage) {{
                                targetPage.style.display = 'block';
                                targetPage.style.visibility = 'visible';
                                
                                // 2. 强制显示所有子元素
                                var allChildren = targetPage.querySelectorAll('*');
                                allChildren.forEach(function(element) {{
                                    if (element.classList.contains('pf')) {{
                                        element.classList.add('opened', 'loaded', 'active');
                                        element.style.display = 'block';
                                        element.style.visibility = 'visible';
                                    }}
                                }});
                                
                                // 3. 处理图片
                                var images = targetPage.querySelectorAll('img');
                                images.forEach(function(img) {{
                                    img.style.display = 'block';
                                    img.style.visibility = 'visible';
                                    if (img.dataset.src) {{
                                        img.src = img.dataset.src;
                                    }}
                                    if (img.dataset.lazySrc) {{
                                        img.src = img.dataset.lazySrc;
                                    }}
                                }});
                                
                                // 4. 处理canvas元素
                                var canvases = targetPage.querySelectorAll('canvas');
                                canvases.forEach(function(canvas) {{
                                    canvas.style.display = 'block';
                                    canvas.style.visibility = 'visible';
                                }});
                                
                                // 5. 处理SVG元素
                                var svgs = targetPage.querySelectorAll('svg');
                                svgs.forEach(function(svg) {{
                                    svg.style.display = 'block';
                                    svg.style.visibility = 'visible';
                                }});
                            }}
                            
                            // 触发重新渲染
                            window.dispatchEvent(new Event('resize'));
                            window.dispatchEvent(new Event('load'));
                        }});
                        
                        // 页面加载完成后再次确保内容显示
                        window.addEventListener('load', function() {{
                            setTimeout(function() {{
                                var targetPage = document.querySelector('{target_selector}');
                                if (targetPage) {{
                                    targetPage.style.display = 'block';
                                    targetPage.style.visibility = 'visible';
                                }}
                            }}, 100);
                        }});
                    </script>
                    """
                    script_tag = BeautifulSoup(script_content, 'html.parser')
                    head.append(script_tag)
            
            return str(soup_copy)
            
        except Exception as e:
            raise Exception(f"创建页面HTML失败: {str(e)}")
    
    def create_standalone_page_html(self, head_content, page_div_html):
        """创建独立的页面HTML（已废弃，保留为兼容性）"""
        html_template = f"""<!DOCTYPE html>
<html>
{head_content}
<body>
    <div style="margin: 0; padding: 20px;">
        {page_div_html}
    </div>
</body>
</html>"""
        return html_template
    
    def convert_page_to_pdf(self, page_html, output_path):
        """将单个页面HTML转换为PDF"""
        try:
            options = {
                'page-size': 'A4',
                'margin-top': '0.2in',
                'margin-right': '0.3in', 
                'margin-bottom': '0.3in',
                'margin-left': '0.2in',
                'encoding': "UTF-8",
                'no-outline': None,
                'enable-local-file-access': None,
                'load-error-handling': 'ignore',
                'load-media-error-handling': 'ignore',
                'disable-smart-shrinking': None,
                'print-media-type': None
            }
            
            pdfkit.from_string(page_html, output_path, options=options)
            
            # 检查生成的PDF页数，如果大于1页则只保留第一页
            self._ensure_single_page_pdf(output_path)
            
            return True
            
        except Exception as e:
            raise Exception(f"PDF转换失败: {str(e)}")
    
    def _ensure_single_page_pdf(self, pdf_path):
        """确保PDF只有一页，如果有多页则只保留第一页"""
        try:
            from PyPDF2 import PdfReader, PdfWriter
            
            # 读取PDF文件
            reader = PdfReader(pdf_path)
            page_count = len(reader.pages)
            
            if page_count > 1:
                print(f"⚠️ 检测到PDF有{page_count}页，将只保留第一页")
                
                # 创建新的PDF写入器，只包含第一页
                writer = PdfWriter()
                writer.add_page(reader.pages[0])
                
                # 重写文件
                with open(pdf_path, 'wb') as output_file:
                    writer.write(output_file)
                
                print(f"✅ 已将PDF裁剪为单页")
            
        except Exception as e:
            print(f"⚠️ 检查PDF页数时出错: {str(e)}")
            # 不抛出异常，因为这不是关键错误
    
    def merge_pdfs(self, pdf_files, output_path):
        """合并多个PDF文件"""
        try:
            print(f"正在合并 {len(pdf_files)} 个PDF文件...")
            
            merger = PdfMerger()
            
            for pdf_file in pdf_files:
                if os.path.exists(pdf_file):
                    merger.append(pdf_file)
                    print(f"添加: {os.path.basename(pdf_file)}")
                else:
                    print(f"⚠️ 文件不存在: {pdf_file}")
            
            with open(output_path, 'wb') as output_file:
                merger.write(output_file)
            
            merger.close()
            print(f"✅ PDF合并完成: {output_path}")
            return True
            
        except Exception as e:
            raise Exception(f"PDF合并失败: {str(e)}")
    
    def cleanup_temp_files(self, temp_files):
        """清理临时文件"""
        for file_path in temp_files:
            try:
                if os.path.exists(file_path):
                    os.remove(file_path)
            except:
                pass
    
    def generate_filename(self, url):
        """根据URL生成文件名"""
        parsed = urlparse(url)
        domain = parsed.netloc.replace('www.', '')
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{domain}_pages_{timestamp}.pdf"
        # 清理文件名中的非法字符
        invalid_chars = '<>:"/\\|?*'
        for char in invalid_chars:
            filename = filename.replace(char, '_')
        return filename
    
    def process_paged_url(self, url, output_dir="./pdfs", custom_filename=None, keep_temp_files=False):
        """处理分页URL转PDF的完整流程"""
        temp_files = []
        
        try:
            # 验证URL
            if not self.validate_url(url):
                raise ValueError("无效的URL格式")
            
            # 创建输出目录
            os.makedirs(output_dir, exist_ok=True)
            
            # 初始化浏览器（在处理所有页面前只初始化一次）
            if not self.init_selenium(headless=True):  # 改回headless模式提高效率
                raise Exception("无法初始化浏览器")
            
            # 获取页面内容（会自动完整滚动页面加载所有内容）
            print("第一次获取页面内容，完整滚动以加载所有动态内容...")
            html_content = self.get_page_content(url)
            
            # 提取各个页面
            pages, original_soup = self.extract_pages_from_html(html_content, url)
            
            if not pages:
                raise Exception("未找到任何页面内容")
            
            print(f"找到 {len(pages)} 个页面，开始逐个处理...")
            
            # 为每个页面生成PDF
            pdf_files = []
            temp_dir = os.path.join(output_dir, "temp")
            os.makedirs(temp_dir, exist_ok=True)
            
            for page in pages:
                temp_pdf_path = os.path.join(temp_dir, f"page_{page['number']:03d}.pdf")
                temp_html_path = os.path.join(temp_dir, f"page_{page['number']:03d}.html")
                
                print(f"\n--- 处理页面 {page['number']}: {page['id']} (data-page-no: {page['data_page_no']}) ---")
                
                # 滚动到当前页面并确保内容已加载
                print(f"滚动到页面 {page['number']} 确保内容加载完整...")
                if page.get('data_page_no'):
                    self._scroll_to_page(page['number'], page['data_page_no'])
                else:
                    self._scroll_to_page(page['number'])
                
                # 等待内容稳定
                time.sleep(2)
                
                # 重新获取当前页面的最新HTML
                print("获取最新的页面HTML...")
                current_html = self.driver.page_source
                current_soup = BeautifulSoup(current_html, 'html.parser')
                
                # 找到最新的页面元素
                updated_page_div = None
                if page.get('data_page_no'):
                    updated_page_div = current_soup.find('div', attrs={'data-page-no': page['data_page_no']})
                if not updated_page_div and page.get('id'):
                    updated_page_div = current_soup.find('div', id=page['id'])
                
                if not updated_page_div:
                    print(f"⚠️ 未找到更新后的页面元素，使用原始元素")
                    updated_page_div = page['div_element']
                    current_soup = original_soup
                
                # 创建只显示当前页面的完整HTML
                page_html = self.create_page_focused_html(
                    current_soup, 
                    updated_page_div, 
                    page['base_url'],
                    page_number=page['number'],
                    data_page_no=page['data_page_no']
                )
                
                # 保存HTML到临时文件
                with open(temp_html_path, 'w', encoding='utf-8') as f:
                    f.write(page_html)
                temp_files.append(temp_html_path)
                
                print(f"转换页面 {page['number']} 为PDF...")
                # 转换为PDF
                self.convert_page_to_pdf(page_html, temp_pdf_path)
                pdf_files.append(temp_pdf_path)
                temp_files.append(temp_pdf_path)
                
                print(f"✅ 页面 {page['number']} 处理完成")
            
            # 生成最终文件名
            if custom_filename:
                final_filename = custom_filename if custom_filename.endswith('.pdf') else f"{custom_filename}.pdf"
            else:
                final_filename = self.generate_filename(url)
            
            final_output_path = os.path.join(output_dir, final_filename)
            
            # 合并PDF
            print(f"\n合并所有PDF文件...")
            self.merge_pdfs(pdf_files, final_output_path)
            
            # 显示临时文件信息
            if keep_temp_files:
                print(f"\n📁 临时文件保存在: {os.path.abspath(temp_dir)}")
                print("包含以下文件:")
                for temp_file in temp_files:
                    if os.path.exists(temp_file):
                        print(f"   - {os.path.basename(temp_file)}")
            
            # 清理临时文件
            if not keep_temp_files:
                self.cleanup_temp_files(temp_files)
                # 删除临时目录
                try:
                    os.rmdir(temp_dir)
                except:
                    pass
            
            return final_output_path
            
        except Exception as e:
            # 出错时清理临时文件
            if not keep_temp_files:
                self.cleanup_temp_files(temp_files)
            raise e
        finally:
            # 关闭浏览器
            self.close_selenium()


def main():
    """主函数"""
    print("=" * 60)
    print("分页HTML转PDF工具")
    print("支持page-container结构的网页，每页单独转换后合并")
    print("=" * 60)
    
    converter = PagedHTMLToPDFConverter()
    
    while True:
        try:
            # 获取用户输入
            print("\n请输入要转换的网页URL (输入 'quit' 退出):")
            url = input("URL: ").strip()
            
            if url.lower() in ['quit', 'exit', 'q']:
                print("感谢使用，再见！")
                break
            
            if not url:
                print("URL不能为空，请重新输入。")
                continue
            
            # 询问输出目录
            print("\n请输入PDF保存目录 (直接回车使用默认目录 './pdfs'):")
            output_dir = input("目录: ").strip()
            if not output_dir:
                output_dir = "./pdfs"
            
            # 询问自定义文件名
            print("\n请输入PDF文件名 (直接回车使用自动生成的文件名):")
            custom_filename = input("文件名: ").strip()
            
            # 询问是否保留临时文件
            print("\n是否保留临时文件？(y/n，默认为n):")
            print("临时文件包括: 每页的HTML文件和PDF文件")
            keep_temp = input().strip().lower() in ['y', 'yes', '是']
            
            # 执行转换
            print(f"\n开始处理URL: {url}")
            output_path = converter.process_paged_url(
                url=url,
                output_dir=output_dir,
                custom_filename=custom_filename if custom_filename else None,
                keep_temp_files=keep_temp
            )
            
            print(f"\n✅ 转换成功！")
            print(f"📁 PDF文件保存位置: {os.path.abspath(output_path)}")
            
            # 询问是否继续
            print("\n是否继续转换其他页面？(y/n)")
            continue_choice = input().strip().lower()
            if continue_choice not in ['y', 'yes', '是']:
                print("感谢使用，再见！")
                break
                
        except KeyboardInterrupt:
            print("\n\n用户中断操作，退出程序。")
            break
        except Exception as e:
            print(f"❌ 错误: {str(e)}")
            print("请检查URL是否正确，或稍后重试。\n")


if __name__ == "__main__":
    main()
