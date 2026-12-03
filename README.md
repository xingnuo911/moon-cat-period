# 月月猫 · 经期小本本

装到手机桌面的经期记录小应用：妈妈的档案、倒计时、日历、补记、趋势图。

## 说明
- 站点由 GitHub Actions 生成：抓取已发布页面（去掉示例日期、去掉跨域 base），用猫图生成图标，产出 index.html / manifest.json / sw.js / assets。
- 数据只存在浏览器本机，不上传。
- 安装：安卓 Chrome/Edge「安装应用」，iPhone Safari「添加到主屏幕」。

## 本地构建
```
pip install pillow
python build.py
```
