#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
精准选择器的抖音上传脚本 - 回退到稳定方案
"""

import asyncio
import sys
from pathlib import Path
from datetime import datetime

# 添加项目根目录到Python路径
sys.path.insert(0, str(Path(__file__).parent))

from conf import BASE_DIR, LOCAL_CHROME_PATH
from utils.files_times import generate_schedule_time_next_day, get_title_and_hashtags
from utils.log import douyin_logger
from utils.base_social_media import set_init_script

class PreciseSelectorUploader:
    """精准选择器上传器"""
    
    def __init__(self, video_file, title, tags, publish_date, account_file):
        self.video_file = video_file
        self.title = title
        self.tags = tags
        self.publish_date = publish_date
        self.account_file = account_file
        self.local_executable_path = LOCAL_CHROME_PATH
        
        # 精准选择器策略（基于之前成功的经验）
        self.precise_selectors = [
            "button[class*='primary-cECiOJ']",  # 最有效的选择器
            "button.button-dhLUZE.primary-cECiOJ.fixed-J908Yw",
            "button[class*='button-dhLUZE'][class*='primary-cECiOJ']",
            "button[style*='width: 120px'][style*='height: 32px']",
            "button:has-text('发布')",
            "text=发布"
        ]
    
    async def upload_video(self):
        """上传视频"""
        from playwright.async_api import async_playwright
        
        async with async_playwright() as playwright:
            # 启动浏览器
            browser = await playwright.chromium.launch(
                headless=False, 
                executable_path=self.local_executable_path,
                args=[
                    '--no-sandbox',
                    '--disable-dev-shm-usage',
                    '--disable-blink-features=AutomationControlled',
                    '--disable-web-security',
                    '--disable-features=VizDisplayCompositor',
                    '--window-size=1200,800',
                    '--start-maximized',
                    '--disable-geolocation',
                    '--disable-location-sharing',
                    '--disable-notifications',
                    '--disable-popup-blocking'
                ]
            )
            
            try:
                # 创建上下文
                context = await browser.new_context(
                    storage_state=str(self.account_file),
                    viewport={'width': 1200, 'height': 800},
                    user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                    permissions=[],
                    geolocation=None
                )
                context = await set_init_script(context)
                page = await context.new_page()
                
                # 访问上传页面
                douyin_logger.info(f"[+] 正在上传: {self.title}")
                await page.goto("https://creator.douyin.com/creator-micro/content/upload")
                await page.wait_for_load_state("networkidle")
                
                # 检查登录状态
                if await self._check_login_required(page):
                    print("\n" + "="*60)
                    print("需要登录!")
                    print("="*60)
                    input("登录完成后按Enter键继续...")
                    await page.reload()
                    await page.wait_for_load_state("networkidle")
                
                # 执行上传流程
                await self._upload_process(page)
                
                # 保存cookie
                await context.storage_state(path=str(self.account_file))
                douyin_logger.success("[+] Cookie已保存!")
                
            except Exception as e:
                douyin_logger.error(f"[-] 上传失败: {e}")
                await page.screenshot(path="upload_error.png", full_page=True)
            finally:
                await browser.close()
    
    async def _check_login_required(self, page):
        """检查是否需要登录"""
        login_indicators = [
            "text=手机号登录",
            "text=扫码登录", 
            "text=登录",
            "[placeholder*='手机号']",
            "[placeholder*='验证码']"
        ]
        
        for indicator in login_indicators:
            if await page.locator(indicator).count() > 0:
                return True
        return False
    
    async def _upload_process(self, page):
        """上传流程"""
        try:
            # 1. 上传文件
            await self._upload_file(page)
            
            # 2. 等待跳转到发布页面
            await self._wait_for_publish_page(page)
            
            # 3. 填充标题和标签
            await self._fill_content(page)
            
            # 4. 等待视频上传完成
            await self._wait_for_upload_complete(page)
            
            # 5. 精准发布
            await self._precise_publish(page)
            
        except Exception as e:
            douyin_logger.error(f"[-] 上传流程异常: {e}")
    
    async def _upload_file(self, page):
        """上传文件"""
        douyin_logger.info("[-] 开始上传文件...")
        
        try:
            await asyncio.sleep(3)
            
            hidden_inputs = await page.locator("input[type='file']").all()
            douyin_logger.info(f"[-] 找到 {len(hidden_inputs)} 个文件输入框")
            
            if hidden_inputs:
                await hidden_inputs[0].set_input_files(str(self.video_file))
                douyin_logger.info("[-] 文件设置成功")
                return True
            else:
                douyin_logger.error("[-] 未找到文件输入框")
                return False
                
        except Exception as e:
            douyin_logger.error(f"[-] 文件上传失败: {e}")
            return False
    
    async def _wait_for_publish_page(self, page):
        """等待跳转到发布页面"""
        douyin_logger.info("[-] 等待跳转到发布页面...")
        
        publish_urls = [
            "https://creator.douyin.com/creator-micro/content/publish",
            "https://creator.douyin.com/creator-micro/content/post/video"
        ]
        
        for url_pattern in publish_urls:
            try:
                await page.wait_for_url(f"{url_pattern}**", timeout=15000)
                douyin_logger.info(f"[+] 成功进入发布页面: {url_pattern}")
                return
            except:
                continue
        
        douyin_logger.warning("[-] 未检测到发布页面跳转，继续执行...")
    
    async def _fill_content(self, page):
        """填充标题和标签"""
        douyin_logger.info("[-] 正在填充标题和标签...")
        
        await asyncio.sleep(3)
        
        # 填充标题
        title_selectors = [
            "input[placeholder*='标题']",
            "input[placeholder*='作品标题']",
            "textarea[placeholder*='标题']",
            ".notranslate",
            "[contenteditable='true']"
        ]
        
        for selector in title_selectors:
            try:
                title_input = page.locator(selector).first
                if await title_input.count() > 0:
                    await title_input.click()
                    await page.keyboard.press("Meta+KeyA")
                    await page.keyboard.type(self.title[:30])
                    douyin_logger.info(f"[-] 标题填充成功: {selector}")
                    break
            except Exception as e:
                douyin_logger.info(f"[-] 标题选择器 {selector} 失败: {e}")
                continue
        
        # 填充标签
        await asyncio.sleep(1)
        try:
            tag_selectors = [
                ".zone-container",
                "[placeholder*='话题']",
                "[placeholder*='标签']",
                "textarea[placeholder*='话题']"
            ]
            
            for selector in tag_selectors:
                if await page.locator(selector).count() > 0:
                    await page.locator(selector).first.click()
                    for tag in self.tags:
                        await page.keyboard.type(f"#{tag} ")
                    douyin_logger.info(f"[-] 标签填充成功: {len(self.tags)}个标签")
                    break
        except Exception as e:
            douyin_logger.warning(f"[-] 标签填充失败: {e}")
    
    async def _wait_for_upload_complete(self, page):
        """等待视频上传完成"""
        douyin_logger.info("[-] 等待视频上传完成...")
        
        max_wait_time = 300
        wait_time = 0
        
        while wait_time < max_wait_time:
            try:
                complete_indicators = [
                    "text=重新上传",
                    "text=上传完成",
                    "text=上传成功",
                    "text=发布"
                ]
                
                for indicator in complete_indicators:
                    if await page.locator(indicator).count() > 0:
                        douyin_logger.success("[-] 视频上传完成!")
                        return
                
                if await page.locator("text=上传失败").count() > 0:
                    douyin_logger.error("[-] 视频上传失败")
                    return
                
                douyin_logger.info("[-] 视频上传中...")
                await asyncio.sleep(5)
                wait_time += 5
                
            except Exception as e:
                douyin_logger.info(f"[-] 上传检查异常: {e}")
                await asyncio.sleep(5)
                wait_time += 5
        
        douyin_logger.warning("[-] 上传超时，继续执行...")
    
    async def _precise_publish(self, page):
        """精准发布 - 使用经过验证的选择器"""
        douyin_logger.info("[-] 开始精准发布...")
        
        try:
            # 等待页面稳定
            await asyncio.sleep(5)
            
            # 处理弹窗
            await self._handle_popups(page)
            
            # 滚动到页面底部
            await self._scroll_to_bottom(page)
            
            # 截图保存当前状态
            timestamp = datetime.now().strftime("%H%M%S")
            screenshot_path = f"precise_publish_{timestamp}.png"
            await page.screenshot(path=screenshot_path, full_page=True)
            douyin_logger.info(f"[-] 已保存截图: {screenshot_path}")
            
            # 使用精准选择器查找发布按钮
            publish_button = await self._find_publish_button_precise(page)
            
            if not publish_button:
                douyin_logger.error("[-] 未找到可用的发布按钮")
                return False
            
            # 点击发布按钮
            await publish_button.click()
            douyin_logger.info("[-] 已点击发布按钮")
            
            # 等待响应
            await asyncio.sleep(5)
            
            # 处理确认对话框
            if await self._handle_confirm_dialog(page):
                douyin_logger.success("[+] 发布成功!")
                return True
            else:
                douyin_logger.warning("[-] 未找到确认对话框")
                return False
                
        except Exception as e:
            douyin_logger.error(f"[-] 精准发布失败: {e}")
            return False
    
    async def _find_publish_button_precise(self, page):
        """使用精准选择器查找发布按钮"""
        douyin_logger.info("[-] 使用精准选择器查找发布按钮...")
        
        for i, selector in enumerate(self.precise_selectors):
            douyin_logger.info(f"[-] 尝试选择器 {i+1}: {selector}")
            
            try:
                elements = await page.locator(selector).all()
                douyin_logger.info(f"[-] 找到 {len(elements)} 个元素")
                
                for j, elem in enumerate(elements):
                    if await elem.is_visible() and await elem.is_enabled():
                        # 验证是否是发布按钮
                        text = await elem.text_content()
                        if text and "发布" in text:
                            douyin_logger.success(f"[+] 找到发布按钮: {selector} (元素{j+1})")
                            douyin_logger.info(f"[-] 按钮文本: '{text.strip()}'")
                            return elem
                        else:
                            douyin_logger.info(f"[-] 元素{j+1}文本: '{text}' (不匹配)")
                            
            except Exception as e:
                douyin_logger.warning(f"[-] 选择器 {selector} 失败: {e}")
                continue
        
        douyin_logger.error("[-] 所有精准选择器都失败了")
        return None
    
    async def _handle_popups(self, page):
        """处理弹窗"""
        douyin_logger.info("[-] 处理弹窗...")
        
        try:
            # 处理位置权限弹窗
            location_popup_selectors = [
                "text=获取您的位置",
                "text=位置信息",
                "text=允许此网站使用您的位置信息",
                "[role='dialog']"
            ]
            
            for selector in location_popup_selectors:
                try:
                    popup = page.locator(selector).first
                    if await popup.count() > 0 and await popup.is_visible():
                        douyin_logger.info(f"[-] 发现弹窗: {selector}")
                        
                        # 尝试关闭弹窗
                        close_selectors = [
                            "button:has-text('一律不允许')",
                            "button:has-text('拒绝')",
                            "button:has-text('取消')",
                            "button:has-text('×')"
                        ]
                        
                        for close_selector in close_selectors:
                            try:
                                close_button = page.locator(close_selector).first
                                if await close_button.count() > 0 and await close_button.is_visible():
                                    await close_button.click()
                                    douyin_logger.info(f"[-] 已关闭弹窗: {close_selector}")
                                    await asyncio.sleep(2)
                                    break
                            except:
                                continue
                        
                        # 如果找不到关闭按钮，按ESC键
                        await page.keyboard.press("Escape")
                        douyin_logger.info("[-] 已按ESC键关闭弹窗")
                        await asyncio.sleep(2)
                        break
                except:
                    continue
            
            # 处理其他弹窗
            await page.keyboard.press("Escape")
            await asyncio.sleep(1)
            
        except Exception as e:
            douyin_logger.warning(f"[-] 处理弹窗失败: {e}")
    
    async def _scroll_to_bottom(self, page):
        """滚动到页面底部"""
        try:
            page_height = await page.evaluate("document.body.scrollHeight")
            douyin_logger.info(f"[-] 页面总高度: {page_height}")
            
            # 滚动到页面底部
            await page.evaluate(f"window.scrollTo({{ top: {page_height}, behavior: 'smooth' }})")
            await asyncio.sleep(2)
            
            # 再向上滚动一点
            await page.evaluate(f"window.scrollTo({{ top: {page_height - 200}, behavior: 'smooth' }})")
            await asyncio.sleep(1)
            
        except Exception as e:
            douyin_logger.warning(f"[-] 滚动失败: {e}")
    
    async def _handle_confirm_dialog(self, page):
        """处理确认对话框"""
        try:
            # 等待可能的确认对话框
            await asyncio.sleep(3)
            
            confirm_selectors = [
                "button:has-text('确认')",
                "button:has-text('确定')",
                "button:has-text('发布')",
                "button:has-text('确认发布')",
                "button:has-text('立即发布')"
            ]
            
            for selector in confirm_selectors:
                try:
                    confirm_button = page.locator(selector).first
                    if await confirm_button.count() > 0 and await confirm_button.is_visible():
                        await confirm_button.click()
                        douyin_logger.info(f"[-] 已点击确认按钮: {selector}")
                        await asyncio.sleep(2)
                        return True
                except:
                    continue
            
            return False
        except Exception as e:
            douyin_logger.warning(f"[-] 处理确认对话框失败: {e}")
            return False

async def main():
    """主函数"""
    print("=" * 60)
    print("精准选择器的抖音视频上传工具")
    print("=" * 60)
    
    # 获取视频文件
    videos_dir = BASE_DIR / "videos"
    mp4_files = list(videos_dir.glob("*.mp4"))
    
    if not mp4_files:
        print("✗ 没有找到视频文件")
        return
    
    print(f"找到 {len(mp4_files)} 个视频文件")
    
    # 生成发布时间
    publish_times = generate_schedule_time_next_day(len(mp4_files), 1, daily_times=[16])
    
    # 设置cookie文件
    account_file = BASE_DIR / "cookies" / "douyin_uploader" / "account.json"
    
    # 上传每个视频
    for index, video_file in enumerate(mp4_files):
        try:
            title, tags = get_title_and_hashtags(str(video_file))
            print(f"\n处理视频 {index + 1}/{len(mp4_files)}: {video_file.name}")
            print(f"标题: {title}")
            print(f"标签: {tags}")
            print(f"发布时间: {publish_times[index].strftime('%Y年%m月%d日 %H:%M')}")
            
            # 创建上传实例
            uploader = PreciseSelectorUploader(
                video_file, 
                title, 
                tags, 
                publish_times[index], 
                str(account_file)
            )
            
            # 执行上传
            await uploader.upload_video()
            
        except Exception as e:
            print(f"✗ 处理视频 {video_file.name} 时发生错误: {e}")
            continue
    
    print("\n✓ 所有视频处理完成!")

if __name__ == "__main__":
    asyncio.run(main())

