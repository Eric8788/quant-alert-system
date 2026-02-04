# 🤖 AI Vibe Coding 部署指南: Zero to Online

本文档专门为 **AI Vibe Coder** (习惯用自然语言编程的开发者) 设计。
我们将部署流程拆解为 **"你要做的 (Human)"** 和 **"AI 要做的 (Prompts)"** 两部分。即使不懂代码细节，只要会"指挥" AI，也能轻松上线。

---

## ✅ 阶段一：人类准备工作 (Human Actions)
*这部分涉及账号注册和支付，AI 帮不了你，必须亲自动手。*

1.  **注册 GitHub 账号**: [github.com](https://github.com/) (代码仓库)
2.  **注册 Vercel 账号**: [vercel.com](https://vercel.com/) (直接用 GitHub 登录)
3.  **购买域名 (可选)**: 推荐 **NameSilo** 或 **腾讯云**。
    *   *NameSilo 支持支付宝，无需备案，适合新手。*
    *   *腾讯云 支付方便，但必须上传身份证实名认证。*

---

## 🤖 阶段二：指挥 AI 准备环境 (AI Actions)
*不要自己手写配置文件，直接把下面的 Prompt 扔给 Antigravity/Cursor。*

### 1. 生成依赖文件
**👉 对 AI 说：**
> "帮我检查项目中的 import引用，生成一个 clean 的 `requirements.txt` 文件，只包含核心依赖。"

### 2. 生成 Vercel 配置
**👉 对 AI 说：**
> "我要部署这个 Python 项目到 Vercel。请帮我创建一个标准的 `vercel.json` 文件。
> 注意：我的入口文件是 `main.py` (或者 app.py)，请确保 rewrite 规则正确指向它。"

### 3. 上传代码到 GitHub
*让 AI 帮你写命令行，你甚至不需要背 Git 指令。*
**👉 对 AI 说：**
> "我想把当前项目推送到 GitHub。请帮我写一个 shell 脚本 (`upload.sh`)，自动执行 git init, add, commit 操作。
> 以及，请告诉我如何在 GitHub 上创建仓库，拿到那个 https 的仓库地址。"

---

## 🖐️ 阶段三：人类主要操作 (The "Last Mile")
*AI 无法点击网页按钮，最后这几步由于需要跨平台操作，建议手动完成。*

### 1. 在 Vercel 导入项目
1.  登录 Vercel Dashboard，点击 **Add New -> Project**。
2.  在列表里找到你刚才上传的 GitHub 仓库，点击 **Import**。
3.  **Deploy**：基本上一路默认，直接点部署按钮。等待撒花 🎉。

### 2. 配置域名 (让你的项目在国内能访问)
*这是最容易卡住的一步，按图索骥即可。*

**第一步：去域名商后台 (如 NameSilo/腾讯云) 配置 DNS**
你需要手动添加两条记录（替换掉默认的）：

*   **记录 1 (CNAME)**:
    *   Type: `CNAME`
    *   Name/Host: `www`
    *   Value/Target: `cname.vercel-dns.com`
*   **记录 2 (A)**:
    *   Type: `A`
    *   Name/Host: `@`
    *   Value/Target: `76.76.21.21` (这是 Vercel 的国内优化 IP)

**第二步：回 Vercel 绑定**
1.  进入 Vercel 项目 -> **Settings** -> **Domains**。
2.  输入你的域名 (如 `myproject.xyz`) -> 点击 **Add**。
3.  等待 1 分钟，变绿即成功！

---

## 💡 总结
*   **你可以不懂** `pip freeze`，但要知道让 AI 生成 `requirements.txt`。
*   **你可以不懂** `git remote add`，但要知道指挥 AI 写 `upload.sh`。
*   **你必须懂** 如何注册账号和点击网页上的 "Deploy" 按钮。

Enjoy deploying! 🚀
