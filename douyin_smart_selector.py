#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
智能选择器获取工具 - 预防CSS样式变化
"""

import asyncio
import sys
from pathlib import Path
from datetime import datetime
import json

# 添加项目根目录到Python路径
sys.path.insert(0, str(Path(__file__).parent))

from conf import BASE_DIR, LOCAL_CHROME_PATH
from utils.log import douyin_logger

class SmartSelectorGenerator:
    """智能选择器生成器"""
    
    def __init__(self):
        self.local_executable_path = LOCAL_CHROME_PATH
    
    async def analyze_publish_button(self, page):
        """分析发布按钮，生成多种选择器"""
        douyin_logger.info("[-] 开始智能分析发布按钮...")
        
        # 1. 基于文本内容的选择器（最稳定）
        text_selectors = await self._generate_text_selectors(page)
        
        # 2. 基于位置的选择器
        position_selectors = await self._generate_position_selectors(page)
        
        # 3. 基于功能属性的选择器
        attribute_selectors = await self._generate_attribute_selectors(page)
        
        # 4. 基于父子关系的选择器
        relationship_selectors = await self._generate_relationship_selectors(page)
        
        # 5. 基于样式特征的选择器
        style_selectors = await self._generate_style_selectors(page)
        
        # 合并所有选择器
        all_selectors = {
            'text_based': text_selectors,
            'position_based': position_selectors,
            'attribute_based': attribute_selectors,
            'relationship_based': relationship_selectors,
            'style_based': style_selectors
        }
        
        return all_selectors
    
    async def _generate_text_selectors(self, page):
        """生成基于文本的选择器（最稳定）"""
        selectors = []
        
        try:
            # 基于文本内容的选择器
            text_patterns = [
                "button:has-text('发布')",
                "button:has-text('立即发布')",
                "button:has-text('确认发布')",
                "[role='button']:has-text('发布')",
                "*:has-text('发布'):visible",
                "text=发布",
                "text=立即发布"
            ]
            
            for pattern in text_patterns:
                try:
                    elements = await page.locator(pattern).all()
                    if elements:
                        for i, elem in enumerate(elements):
                            if await elem.is_visible():
                                selectors.append({
                                    'selector': pattern,
                                    'type': 'text',
                                    'priority': 1,  # 最高优先级
                                    'description': f'基于文本内容的选择器 #{i+1}'
                                })
                                break
                except:
                    continue
            
        except Exception as e:
            douyin_logger.warning(f"[-] 生成文本选择器失败: {e}")
        
        return selectors
    
    async def _generate_position_selectors(self, page):
        """生成基于位置的选择器"""
        selectors = []
        
        try:
            # 基于位置的选择器
            position_patterns = [
                "button:last-of-type",  # 最后一个按钮
                "button:nth-last-child(1)",  # 倒数第一个按钮
                "button:nth-last-child(2)",  # 倒数第二个按钮
                "form button:last-child",  # 表单中的最后一个按钮
                ".footer button",  # 页脚中的按钮
                ".bottom button",  # 底部的按钮
                "[class*='footer'] button",  # 包含footer的容器中的按钮
                "[class*='bottom'] button",  # 包含bottom的容器中的按钮
            ]
            
            for pattern in position_patterns:
                try:
                    elements = await page.locator(pattern).all()
                    for i, elem in enumerate(elements):
                        if await elem.is_visible():
                            text = await elem.text_content()
                            if text and "发布" in text:
                                selectors.append({
                                    'selector': pattern,
                                    'type': 'position',
                                    'priority': 2,
                                    'description': f'基于位置的选择器: {text.strip()}'
                                })
                except:
                    continue
                    
        except Exception as e:
            douyin_logger.warning(f"[-] 生成位置选择器失败: {e}")
        
        return selectors
    
    async def _generate_attribute_selectors(self, page):
        """生成基于属性的选择器"""
        selectors = []
        
        try:
            # 基于属性的选择器
            attribute_patterns = [
                "button[type='submit']",  # 提交按钮
                "button[role='button']",  # 角色为button
                "[data-testid*='publish']",  # 测试ID包含publish
                "[data-testid*='submit']",  # 测试ID包含submit
                "[aria-label*='发布']",  # aria标签包含发布
                "[aria-label*='publish']",  # aria标签包含publish
                "[title*='发布']",  # title包含发布
                "[name*='publish']",  # name包含publish
                "[id*='publish']",  # id包含publish
                "[class*='submit']",  # class包含submit
                "[class*='confirm']",  # class包含confirm
            ]
            
            for pattern in attribute_patterns:
                try:
                    elements = await page.locator(pattern).all()
                    for i, elem in enumerate(elements):
                        if await elem.is_visible():
                            text = await elem.text_content()
                            if text and ("发布" in text or not text.strip()):
                                selectors.append({
                                    'selector': pattern,
                                    'type': 'attribute',
                                    'priority': 3,
                                    'description': f'基于属性的选择器: {pattern}'
                                })
                except:
                    continue
                    
        except Exception as e:
            douyin_logger.warning(f"[-] 生成属性选择器失败: {e}")
        
        return selectors
    
    async def _generate_relationship_selectors(self, page):
        """生成基于父子关系的选择器"""
        selectors = []
        
        try:
            # 基于父子关系的选择器
            relationship_patterns = [
                "form > button",  # 表单的直接子按钮
                "[class*='form'] button",  # 表单容器中的按钮
                "[class*='modal'] button",  # 模态框中的按钮
                "[class*='dialog'] button",  # 对话框中的按钮
                "[class*='panel'] button",  # 面板中的按钮
                "[class*='container'] > button",  # 容器的直接子按钮
                ".actions button",  # 操作区域的按钮
                ".buttons button",  # 按钮组中的按钮
                "[class*='action'] button",  # 动作容器中的按钮
                "[class*='control'] button",  # 控制区域中的按钮
            ]
            
            for pattern in relationship_patterns:
                try:
                    elements = await page.locator(pattern).all()
                    for i, elem in enumerate(elements):
                        if await elem.is_visible():
                            text = await elem.text_content()
                            if text and "发布" in text:
                                selectors.append({
                                    'selector': pattern,
                                    'type': 'relationship',
                                    'priority': 4,
                                    'description': f'基于关系的选择器: {text.strip()}'
                                })
                except:
                    continue
                    
        except Exception as e:
            douyin_logger.warning(f"[-] 生成关系选择器失败: {e}")
        
        return selectors
    
    async def _generate_style_selectors(self, page):
        """生成基于样式特征的选择器（最不稳定）"""
        selectors = []
        
        try:
            # 基于样式特征的选择器
            style_patterns = [
                "button[style*='background']",  # 有背景色的按钮
                "button[style*='color']",  # 有文字颜色的按钮
                "button[class*='primary']",  # 主要按钮
                "button[class*='danger']",  # 危险按钮
                "button[class*='success']",  # 成功按钮
                "button[class*='btn']",  # 通用按钮类
                "button[class*='button']",  # 按钮类
            ]
            
            for pattern in style_patterns:
                try:
                    elements = await page.locator(pattern).all()
                    for i, elem in enumerate(elements):
                        if await elem.is_visible():
                            text = await elem.text_content()
                            if text and "发布" in text:
                                selectors.append({
                                    'selector': pattern,
                                    'type': 'style',
                                    'priority': 5,  # 最低优先级
                                    'description': f'基于样式的选择器: {text.strip()}'
                                })
                except:
                    continue
                    
        except Exception as e:
            douyin_logger.warning(f"[-] 生成样式选择器失败: {e}")
        
        return selectors
    
    async def test_selectors(self, page, selectors_dict):
        """测试所有选择器的有效性"""
        douyin_logger.info("[-] 测试选择器有效性...")
        
        tested_selectors = []
        
        # 按优先级排序所有选择器
        all_selectors = []
        for category, selectors in selectors_dict.items():
            all_selectors.extend(selectors)
        
        # 按优先级排序
        all_selectors.sort(key=lambda x: x['priority'])
        
        for selector_info in all_selectors:
            selector = selector_info['selector']
            try:
                elements = await page.locator(selector).all()
                valid_elements = []
                
                for elem in elements:
                    if await elem.is_visible() and await elem.is_enabled():
                        text = await elem.text_content()
                        if text and "发布" in text:
                            valid_elements.append(elem)
                
                if valid_elements:
                    selector_info['valid'] = True
                    selector_info['element_count'] = len(valid_elements)
                    tested_selectors.append(selector_info)
                    douyin_logger.info(f"[✓] 有效选择器: {selector}")
                else:
                    selector_info['valid'] = False
                    douyin_logger.info(f"[✗] 无效选择器: {selector}")
                    
            except Exception as e:
                selector_info['valid'] = False
                selector_info['error'] = str(e)
                douyin_logger.warning(f"[✗] 选择器测试失败: {selector} - {e}")
        
        return tested_selectors
    
    async def generate_fallback_strategy(self, tested_selectors):
        """生成降级策略"""
        douyin_logger.info("[-] 生成降级策略...")
        
        # 按优先级和有效性排序
        valid_selectors = [s for s in tested_selectors if s.get('valid', False)]
        valid_selectors.sort(key=lambda x: x['priority'])
        
        strategy = {
            'primary_selectors': valid_selectors[:3],  # 前3个作为主选择器
            'fallback_selectors': valid_selectors[3:6],  # 接下来3个作为备用
            'emergency_selectors': [  # 紧急备用选择器
                {
                    'selector': "button:has-text('发布')",
                    'type': 'emergency',
                    'priority': 1,
                    'description': '紧急备用文本选择器'
                },
                {
                    'selector': "text=发布",
                    'type': 'emergency', 
                    'priority': 2,
                    'description': '紧急备用纯文本选择器'
                }
            ]
        }
        
        return strategy

async def analyze_douyin_selectors():
    """分析抖音发布按钮选择器"""
    from playwright.async_api import async_playwright
    
    generator = SmartSelectorGenerator()
    
    async with async_playwright() as playwright:
        # 启动浏览器
        browser = await playwright.chromium.launch(
            headless=False,
            executable_path=generator.local_executable_path,
            args=[
                '--no-sandbox',
                '--disable-dev-shm-usage',
                '--disable-geolocation',
                '--disable-notifications'
            ]
        )
        
        try:
            # 创建上下文
            account_file = BASE_DIR / "cookies" / "douyin_uploader" / "account.json"
            context = await browser.new_context(
                storage_state=str(account_file) if account_file.exists() else None,
                viewport={'width': 1200, 'height': 800}
            )
            page = await context.new_page()
            
            print("\n" + "="*60)
            print("智能选择器分析工具")
            print("="*60)
            print("请手动导航到抖音发布页面，确保发布按钮可见")
            print("然后按Enter键开始分析...")
            print("="*60)
            
            input("准备好后按Enter键继续...")
            
            # 分析选择器
            selectors_dict = await generator.analyze_publish_button(page)
            
            # 测试选择器
            tested_selectors = await generator.test_selectors(page, selectors_dict)
            
            # 生成降级策略
            strategy = await generator.generate_fallback_strategy(tested_selectors)
            
            # 保存结果
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            result_file = f"selector_analysis_{timestamp}.json"
            
            result = {
                'timestamp': timestamp,
                'all_selectors': selectors_dict,
                'tested_selectors': tested_selectors,
                'strategy': strategy
            }
            
            with open(result_file, 'w', encoding='utf-8') as f:
                json.dump(result, f, ensure_ascii=False, indent=2)
            
            print(f"\n分析结果已保存到: {result_file}")
            
            # 显示推荐的选择器策略
            print("\n" + "="*60)
            print("推荐的选择器策略")
            print("="*60)
            
            print("\n🥇 主要选择器（优先使用）:")
            for i, selector in enumerate(strategy['primary_selectors'], 1):
                print(f"{i}. {selector['selector']}")
                print(f"   类型: {selector['type']}, 优先级: {selector['priority']}")
                print(f"   描述: {selector['description']}")
                print()
            
            print("🥈 备用选择器:")
            for i, selector in enumerate(strategy['fallback_selectors'], 1):
                print(f"{i}. {selector['selector']}")
                print(f"   类型: {selector['type']}")
                print()
            
            print("🆘 紧急备用选择器:")
            for i, selector in enumerate(strategy['emergency_selectors'], 1):
                print(f"{i}. {selector['selector']}")
                print()
            
        except Exception as e:
            douyin_logger.error(f"[-] 分析失败: {e}")
        finally:
            await browser.close()

if __name__ == "__main__":
    asyncio.run(analyze_douyin_selectors())

