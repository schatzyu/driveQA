# 德国 B 类驾照理论考试刷题 App

本项目已将原始 DOCX 题库预处理为 JSON + WebP 图片资源，在线运行时不再要求上传 110 MB Word 文件。

## 本地运行

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## 免费部署

1. 将整个项目文件夹上传到你自己的 GitHub 仓库（不要把原始 110 MB DOCX 再上传）。
2. 打开 https://share.streamlit.io/ 并使用 GitHub 账号登录。
3. 选择仓库、分支 `main`、入口文件 `app.py`，点击 Deploy。
4. 部署成功后获得 `https://你的应用名.streamlit.app` 网址。
5. 手机打开该网址：iPhone 用 Safari 的“添加到主屏幕”；Android 用 Chrome 的“安装应用”或“添加到主屏幕”。

## 进度说明

进度通过浏览器 localStorage 保存在当前手机浏览器中，不需要账号，也不与电脑同步。清理浏览器网站数据、换手机或换浏览器可能导致进度丢失。

## 重要说明

本应用未设置登录。任何获得网址的人都可能访问题库页面。Streamlit Community Cloud 免费应用在连续 12 小时无访问后可能休眠，重新访问时需要唤醒。免费服务也不提供永久在线保证。
