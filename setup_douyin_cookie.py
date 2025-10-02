#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
抖音Cookie设置脚本 - 改进版本
"""

import asyncio
import os
import sys
from pathlib import Path

# 添加项目根目录到Python路径
sys.path.insert(0, str(Path(__file__).parent))

from conf import BASE_DIR
from uploader.douyin_uploader.main import douyin_setup

async def setup_douyin_cookie():
    """设置抖音cookie"""
    print("=" * 50)
    print("抖音Cookie设置工具")
    print("=" * 50)
    
    # 确保cookies目录存在
    cookie_dir = BASE_DIR / "cookies" / "douyin_uploader"
    cookie_dir.mkdir(parents=True, exist_ok=True)
    
    account_file = cookie_dir / "account.json"
    
    print(f"Cookie文件路径: {account_file}")
    
    if account_file.exists():
        print("✓ 发现现有cookie文件")
        choice = input("是否要重新获取cookie? (y/n): ").lower().strip()
        if choice != 'y':
            print("使用现有cookie文件")
            return str(account_file)
    
    print("\n即将打开浏览器进行登录...")
    print("请按照以下步骤操作:")
    print("1. 浏览器会自动打开抖音创作者中心")
    print("2. 使用手机扫码登录")
    print("3. 登录成功后，在浏览器调试器中点击'继续'按钮")
    print("4. 脚本会自动保存cookie并关闭浏览器")
    print("\n按Enter键开始...")
    input()
    
    try:
        print("正在启动浏览器...")
        await douyin_setup(str(account_file), handle=True)
        
        if account_file.exists():
            print("✓ Cookie获取成功!")
            print(f"Cookie已保存到: {account_file}")
            return str(account_file)
        else:
            print("✗ Cookie获取失败，请重试")
            return None
            
    except KeyboardInterrupt:
        print("\n用户取消操作")
        return None
    except Exception as e:
        print(f"✗ 发生错误: {e}")
        return None

def main():
    """主函数"""
    try:
        cookie_file = asyncio.run(setup_douyin_cookie())
        if cookie_file:
            print(f"\n✓ 设置完成! Cookie文件: {cookie_file}")
            print("现在可以运行上传脚本了:")
            print("python examples/upload_video_to_douyin.py")
        else:
            print("\n✗ 设置失败，请重试")
    except Exception as e:
        print(f"发生错误: {e}")

if __name__ == "__main__":
    main()


