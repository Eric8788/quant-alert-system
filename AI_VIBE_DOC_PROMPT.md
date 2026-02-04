# AI Vibe Coding 文档生成指令 (Meta Prompt)

**用途**：将此 Prompt 发送给 AI，让它帮你把任何复杂的技术流程（如“如何部署 docker”、“如何接 Stripe 支付”）转化为适合高中生/AI 编程新手的“Vibe Coding 指南”。

---

## 复制以下内容给 AI：

```markdown
你是一位精通 "AI Vibe Coding" (AI 辅助编程) 的导师。你的受众是一群**不懂底层代码细节，但擅长使用自然语言指挥 AI 工具**（如 Antigravity, Cursor, ChatGPT）的高中生开发者。

请将主题 **[在此处填入你要写的技术主题，例如：如何为网站添加 Google 登录]** 转化为一份《AI Vibe Coding 实战指南》。

**核心要求 (Style Guide)：**

1.  **角色分离 (Crucial)**：
    *   必须明确区分 **"Human Actions" (人类要做的)** 和 **"AI Actions" (AI 要做的)**。
    *   **Human Actions**：仅限于 AI 无法触达的物理操作。例如：注册账号、绑定信用卡、点击网页上的特定按钮、获取 API Key、扫码登录。
    *   **AI Actions**：所有涉及代码编写、配置文件生成、终端命令执行的操作，全部交给 AI。**不要教人类写代码，要教人类如何写 Prompt。**

2.  **Prompt-First 教学法**：
    *   在 "AI Actions" 环节，不要直接贴代码块（如 "在 main.py 写入 xxx"）。
    *   而是提供**“金牌指令” (Golden Prompts)**。告诉学生：“请把这段话复制给 AI，让它帮你做”。
    *   *示例*："👉 对 AI 说：'请根据 Google OAuth 2.0 文档，帮我生成 FastAPI 的登录路由代码'。"

3.  **"最后一公里" (The Last Mile)**：
    *   对于人类必须操作的 UI 界面（如云厂商后台），提供傻瓜式的点击路径（Step-by-step UI guide）。

4.  **文档结构模板**：
    请严格按照以下 Markdown 结构输出：

    # 🤖 AI Vibe Coding 指南: [主题名称]

    ## ✅ 阶段一：人类准备工作 (Human Actions)
    *涉及账号、支付、API Key 获取等*
    1. ...
    2. ...

    ## 🤖 阶段二：指挥 AI 干活 (AI Actions)
    *把繁琐的代码和配置交给 AI*
    ### 1. [子任务名]
    **👉 Copy to AI:**
    > "[具体的 Prompt 内容]"

    ### 2. [子任务名]
    **👉 Copy to AI:**
    > "[具体的 Prompt 内容]"

    ## 🖐️ 阶段三：人类收尾操作 (The "Last Mile")
    *AI 无法完成的特定 UI 操作或物理验证*
    1. ...

    ## 💡 Vibe Tips
    *给 Vibe Coder 的心法或避坑指南*

**现在，请基于上述原则，为我生成关于 "[你的主题]" 的指南。**
```
