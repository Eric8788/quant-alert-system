# 🌊 AI Vibe Coding 全流程实战手册 (End-to-End)

这份手册专为 **AI Club 开发者** 设计。无论是做一个简单的网页，还是复杂的 SaaS 工具，遵循这套 "AI 协同" 流程，能让你从 idea 到上线的效率提升 10 倍。

---

## 🗺️ 流程概览 (The Workflow)

1.  **定义 (Define)**: 让 AI 充当产品经理，把脑洞变成专业的 PRD (产品需求文档)。
2.  **设计 (Design)**: 人类/AI 出原型图，确定视觉风格。
3.  **开发 (Develop)**: 指挥 Antigravity/Cursor 将设计图转化为代码。
4.  **部署 (Deploy)**: 根据项目类型选择上云方案。

---

## 🧠 第一阶段：从脑洞到 PRD (产品定义)
*你的目标不是写代码，而是把需求讲清楚。*

### ✅ Human Actions
*   在纸上或备忘录里写下你的**一句话想法**。
    *   *例子*："我想做一个给高中生用的背单词网页，风格要像游戏一样酷。"

### 🤖 AI Actions (DeepSeek/ChatGPT/Gemini)
**👉 Copy to AI:**
> "你是一位并在大厂工作多年的**高级产品经理 (Senior PM)** 和 **技术架构师**。
> 我想开发一个产品：[在这里填入你的一句话想法]。
> 
> 请帮我生成一份详细的 **PRD (产品需求文档)**，必须包含以下章节：
> 1.  **核心功能列表 (MVP Feature List)**：区分哪些是必须做的，哪些是未来做的。
> 2.  **用户流程图 (User Flow)**：用户进来第一步点哪，第二步看到什么。
> 3.  **技术选型 (Tech Stack)**：推荐适合独立开发的展现效果最好的前端栈（如 React/Tailwind/Framer Motion）和最轻量的后端栈（如 Python FastAPI 或 Next.js Server Actions）。
> 4.  **UI/UX 风格定义**：请给出具体的色彩、字体、氛围描述（例如：Cyberpunk, Glassmorphism, Brutalism），并推荐配色方案。
> 5.  **数据结构设计**：需要存哪些数据字段。"

---

## 🎨 第二阶段：设计可视化 (Visuals)
*AI 还是看不懂纯文字，给它图片是最高效的沟通方式。*

### ✅ Human Actions
*   **方案 A (推荐)**：使用 **Figma** 或 **Pencil** 画出简单的线框图（画清楚按钮在哪，文字在哪即可，不需要好看）。
*   **方案 B (偷懒)**：去 Dribbble/Pinterest 找一张你觉得好看的别人的网页截图，告诉 AI "我就要模仿这个布局和配色"。

### 🤖 AI Actions
*   *此阶段 AI 主要是辅助配色或生成素材，重点在下一阶段。*

---

## 💻 第三阶段：全栈开发 (Implementation)
*这是 Antigravity (Project IDX / Cursor) 的主场。*

### ✅ Human Actions
*   创建项目文件夹。
*   把 PRD 文档和设计图/参考图准备好。

### 🤖 AI Actions (指挥 Antigravity)
**👉 Round 1: 初始化项目**
> "我是这个项目的 Tech Lead。请阅读我的 [PRD文档] 和 [设计图/参考图]。
> 我们选定的技术栈是：[填入第一阶段 AI 推荐的栈，如 Next.js + Tailwind]。
> 请帮我初始化项目结构，安装所有必要的依赖，并配置好 Tailwind 等样式库。
> **要求**：先不要写业务逻辑，先确保 Hello World 页面能跑通且样式配置正确。"

**👉 Round 2: 前端组件 (UI First)**
> "现在开始通过前端组件。请看这张 [截图/设计图]。
> 请用 Tailwind CSS 完美复刻这个 [导航栏/主要卡片/Hero Section]。
> **注意**：颜色请严格吸取图片中的配色，动画效果要顺滑。
> 请生成代码，并告诉我如果要在浏览器预览需要运行什么命令。"

**👉 Round 3: 对接逻辑 (Logic & API)**
> "界面很好。现在我们需要数据。
> 1. 请根据 PRD 中的数据结构，帮我写一个模拟的 JSON 数据文件 (Note: 先用 Mock Data，不要直接连数据库，便于调试)。
> 2. 修改前端代码，让界面从这个 JSON 中读取数据并渲染。
> 3. (如果是后端项目) 请帮我写 FastAPI 接口，替换掉 Mock Data。"

---

## 🚀 第四阶段：上云部署 (Deployment)
*根据你的项目类型，选择不同的 Prompt。*

### 🟢 情况 A：纯静态网页 / 前端演示 (无复杂后台)
*适用：作品集、计算器、无数据库应用*
*   **平台**：Vercel
*   **Prompt**：*(参考之前的 Vercel 部署指南)*
    > "我要部署到 Vercel，请帮我检查项目配置，生成 vercel.json。"

### 🔵 情况 B：全栈应用 (有 Python 后台 / 数据库)
*适用：论坛、电商、即时通讯*
*   **平台**：Railway 或 Zeabur (比 VPS 更适合小白的容器平台)
*   **Prompt**:
    > "我的项目包含 Python 后端和数据库。Vercel 无法满足长驻后台的需求。
    > 请教我如何使用 **Railway** 或 **Zeabur** 进行部署。
    > 1. 请帮我生成 `Dockerfile`，确保 Python 环境正确。
    > 2. 请告诉我如何在 Railway 上配置 Postgres 数据库环境变量。"

---

## 💡 Vibe Coding 心法
1.  **不懂就问 PM**：如果开发卡住了，回头问第一阶段的 AI PM："这个功能逻辑太复杂，有没有更简单的 MVP 替代方案？"
2.  **视觉优先**：先让 AI 把界面做漂亮（HTML/CSS），再让 AI 往里面填逻辑（JS/Python）。看着漂亮的东西开发，心情会更好。
3.  **报错即 Prompt**：遇到报错，直接把 `Error Log` 甩给 AI，不要自己瞎猜。
