#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试Cookie有效性
"""

import asyncio
import sys
from pathlib import Path

# 添加项目根目录到Python路径
sys.path.insert(0, str(Path(__file__).parent))

from conf import BASE_DIR
from uploader.douyin_uploader.main import cookie_auth

async def test_cookie():
    """测试cookie有效性"""
    account_file = BASE_DIR / "cookies" / "douyin_uploader" / "account.json"
    
    print(f"测试Cookie文件: {account_file}")
    
    if not account_file.exists():
        print("✗ Cookie文件不存在")
        return False
    
    print(f"✓ Cookie文件存在，大小: {account_file.stat().st_size} 字节")
    
    try:
        result = await cookie_auth(str(account_file))
        if result:
            print("✓ Cookie验证成功")
            return True
        else:
            print("✗ Cookie验证失败")
            return False
    except Exception as e:
        print(f"✗ Cookie验证异常: {e}")
        return False

async def main():
    """主函数"""
    print("=" * 50)
    print("Cookie有效性测试")
    print("=" * 50)
    
    result = await test_cookie()
    
    if result:
        print("\n✓ Cookie有效，可以开始上传")
    else:
        print("\n✗ Cookie无效，请重新获取")
        print("运行: python setup_douyin_cookie.py")

if __name__ == "__main__":
    asyncio.run(main())


