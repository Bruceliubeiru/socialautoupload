# 抖音自动上传工具

## 🎯 核心文件

### 主要脚本
- **`douyin_precise_upload.py`** - 精准选择器版本（推荐使用）
- **`douyin_auto_upload.py`** - 原始成功版本
- **`douyin_smart_selector.py`** - 智能选择器分析工具

### 文档
- **`DOUYIN_UPLOAD_GUIDE.md`** - 抖音上传使用指南
- **`ADAPTIVE_SELECTOR_GUIDE.md`** - 自适应选择器策略指南

### 成功截图
- **`douyin_upload_success.png`** - 上传成功验证截图

## 🚀 快速开始

```bash
# 使用推荐版本
python douyin_precise_upload.py
```

## ✨ 特性

- ✅ 精准的CSS选择器策略
- ✅ 自动弹窗处理
- ✅ 智能滚动定位
- ✅ 完整的错误处理
- ✅ 截图保存功能
- ✅ Cookie自动保存
- ✅ 批量上传支持

## 📝 使用说明

1. 确保已登录抖音创作者中心
2. 将视频文件放在 `videos/` 目录
3. 运行脚本即可自动上传

## 🔧 技术特点

- 使用 `button[class*='primary-cECiOJ']` 精准选择器
- 支持多层次选择器降级策略
- 自动处理位置权限弹窗
- 智能等待上传完成
- 完整的发布流程自动化

