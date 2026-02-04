# 🐙 GitHub 上传指南 (GitHub Upload Guide)

您可以通过以下简单的步骤将本项目上传到 GitHub。

## 第一步：准备本地仓库
我为您准备了一个脚本，可以自动初始化仓库并保存当前的所有代码。

1. 打开终端 (Terminal)。
2. 运行以下命令（赋予权限并运行）：
   ```bash
   chmod +x upload_to_github.sh
   ./upload_to_github.sh
   ```
   *这个脚本会帮您执行 `git init`, `git add .`, `git commit` 等枯燥的操作。*

## 第二步：在 GitHub 上创建仓库。
1. 登录您的 GitHub 账号。
2. 点击右上角的 **+** 号 -> **New repository** (新建仓库)。
3. **Repository name**: 输入 `quant-alert-system` (或者您喜欢的名字)。
4. **Public/Private**: 选择 **Public** (公开) 或 **Private** (私有)。
5. 其他不用管，直接划到最下面点击 **Create repository**。

## 第三步：关联并推送
在 GitHub 创建完页面后，你会看到一堆代码提示。找到 **"…or push an existing repository from the command line"** 这一栏。

复制那两行代码，看起来像这样：
```bash
git remote add origin https://github.com/YOUR_USERNAME/quant-alert-system.git
git branch -M main
git push -u origin main
```

回到您的终端，**粘贴并运行**这几行代码。

---

## 🎉 完成！
如果终端显示 `Branch 'main' set up to track remote branch 'main' from 'origin'.`，说明上传成功了！
您只需要刷新 GitHub 页面，就能看到所有的代码文件。

## 下次更新代码怎么办？
以后如果您修改了代码，只需要运行：

```bash
git add .
git commit -m "update code"
git push
```
