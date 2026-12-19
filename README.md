# TurtleNews

一个适合添加到 iPhone 主屏幕的每日资讯 PWA。

## 当前版本

- 移动端优先的日报阅读界面
- 国际、国内、科技、财经分类筛选
- 原文链接和更新时间
- PWA 主屏幕安装支持
- GitHub Actions 每天自动抓取 RSS 并更新 `data/today.json`

## GitHub Pages

在仓库设置中打开 **Settings → Pages**，将构建来源选为 `GitHub Actions`。部署完成后，网址通常是：

```text
https://你的用户名.github.io/TurtleNews/
```

## 日报任务

工作流每天北京时间 06:00 运行，也可以在 Actions 页面手动点击 `Run workflow`。

第一版使用 RSS 标题和摘要。后续可以在 `scripts/generate_digest.py` 中接入 AI 摘要、NewsNow、RSSHub 和更多信源。
