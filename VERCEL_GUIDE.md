# ▲ Vercel 部署指南

虽然 Vercel 不适合 24 小时后台挂机，但用来**免费演示**网站功能是非常棒的。既然您已经上传了 GitHub，部署 Vercel 只需要 1 分钟。

## 第一步：准备配置 (已完成)
我刚刚为您创建了 `vercel.json` 文件。这是 Vercel 识别 Python 项目的关键。
**您需要先提交这个新文件到 GitHub：**
1. 在 VS Code 左侧 Git 面板。
2. 您会看到 `vercel.json` 是新增的。
3. 点击 `+` (暂存)，输入 "add vercel config"，点击 `Commit`，然后 `Sync Changes`。

## 第二步：在 Vercel 导入项目
1. 打开浏览器访问 [vercel.com](https://vercel.com) 并登录 (使用 GitHub 账号登录最方便)。
2. 点击控制台右上角的 **Add New ...** -> **Project**。
3. 在左侧 **Import Git Repository** 列表中，找到您的 `quant-alert-system`，点击 **Import**。

## 第三步：配置与部署
1. **Framework Preset**: 选择 `Other` (或者它自动识别为 Python)。
2. **Root Directory**: 保持默认 `./`。
3. **Environment Variables** (环境变量):
   *   本项目暂时不需要特殊的 key，这步可以跳过。
4. 点击 **Deploy**。

## 第四步：等待与访问
Vercel 会自动开始构建（Building）。
*   等待约 30-60 秒。
*   如果看到满屏撒花的特效，说明成功了！
*   点击卡片上的截图或域名（通常是 `quant-alert-system-xxxx.vercel.app`）即可访问。

---
### ⚠️ 注意事项
*   **国内访问**：Vercel 分配的 `vercel.app` 域名在国内经常无法访问（被墙）。您可能需要挂梯子才能看到演示效果，或者绑定自己的域名。
*   **无后台运行**：记得，当您关闭网页后，后台的报警监测就会停止。它不会在您睡觉时给您发通知。
