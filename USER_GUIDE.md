# 🚀 量化警报系统使用指南 (Quantitative Alert System)

本手册由您的 AI 助手生成，旨在帮助您稳定管理服务器及其公网隧道。

## 1. 快速启动与关闭 (一键控制)

为了方便管理，项目中已创建 `start_all.sh` 脚本。

### 启动服务
在终端进入项目目录并执行：
```bash
./start_all.sh
```
该脚本会同时启动 **FastAPI 后端** 和 **Ngrok 隧道**。

### 关闭服务
在正在运行的终端界面直接按下：
**`Ctrl + C`**
脚本会自动清理所有后台进程，释放 8000 端口。

---

## 2. 远程访问信息

当前的公网访问地址（已通过 Ngrok 稳定）：
- **主页 (Dashboard):** [https://unqualifyingly-nonregimented-rea.ngrok-free.dev/](https://unqualifyingly-nonregimented-rea.ngrok-free.dev/)
- **数据接口 (API):** `https://unqualifyingly-nonregimented-rea.ngrok-free.dev/data`

> [!NOTE]
> 由于您已绑定 Ngrok Authtoken，该地址通常是**固定且稳定**的。

---

## 3. 常见操作

### 查看隧道运行状态
如果您想查看 Ngrok 实时生成的 URL 或连接日志，可以运行：
```bash
tail -f ngrok.log
```

### 解决端口冲突 (8000 端口被占用)
如果您在启动时提示端口被占用，可以先运行以下命令强制杀掉残留进程：
```bash
pkill -f "main.py\|ngrok"
```

---

## 4. 关键文件说明
- `main.py`: 后端逻辑与量化警报引擎。
- `static/`: 前端可视化界面。
- `start_all.sh`: 一键启动/关闭控制脚本。
- `ngrok.log`: 存储隧道运行时生成的日志。

---

## 5. 多项目协作建议
如果您要在另一个 Workshop (如 Snake.io) 使用 8000 端口，**必须先关闭本服务**后再在另一个项目中启动。若需同时运行，请让另一个项目的 Agent 使用其他端口 (如 3000) 并开启新的 Ngrok 隧道。
