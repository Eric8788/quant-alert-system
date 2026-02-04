# ☁️ 云服务器部署指南 (Deployment Guide)

为了实现 **24小时不间断运行** 且 **国内访问速度快**、**成本低**，我为您定制了以下部署方案。

## 🏆 推荐方案：腾讯云轻量应用服务器 (香港区)

**为什么选择腾讯云香港 (Tencent Cloud HK)?**
1.  **免备案**：香港服务器不需要复杂的 ICP 备案流程，即买即用。
2.  **速度快**：腾讯云香港到大陆的线路优化较好（CN2/直连），延迟低，不仅您访问快，程序抓取 Yahoo Finance 数据也比国内服务器稳。
3.  **成本低**：轻量应用服务器 (Lighthouse) 价格便宜，通常在 **24~34元人民币/月** 左右。
4.  **环境独立**：完全独立于您的工作电脑，关机也不影响服务运行。

---

## 🚀 部署步骤 (保姆级教程)

### 第一步：购买服务器
1.  登录 [腾讯云官网](https://cloud.tencent.com/)。
2.  搜索 **"轻量应用服务器"** (Lighthouse)。
3.  点击 "立即购买" 或 "新建"。
4.  **地域**：选择 **中国香港** (关键！)。
5.  **镜像**：选择 **Docker CE** (系统会自动帮您装好 Docker，省事) 或者 **Ubuntu 20.04/22.04**。
6.  **配置**：入门配置 (如 2核 2G 或 1核 1G) 对本项目完全够用。
7.  付款购买。

### 第二步：上传代码
您需要将本地的项目文件上传到服务器。
*   **方法 A (推荐 Mac 用户)**：在您的电脑终端使用 `scp` 命令。
    ```bash
    # 假设您的服务器 IP 是 123.45.67.89，用户是 ubuntu
    # 在项目根目录下执行：
    scp -r . ubuntu@123.45.67.89:~/quant-alert-system
    ```
*   **方法 B**：使用 FileZilla 等 FTP 工具上传。

### 第三步：登录服务器并运行
1.  在腾讯云控制台点击 "登录" (或在终端 SSH 登录)。
2.  进入上传的目录：
    ```bash
    cd quant-alert-system
    ```
3.  **构建并运行 (使用 Docker)**
    我已经为您准备好了 `Dockerfile`，只需两条命令即可启动：

    ```bash
    # 1. 构建镜像 (给它起个名字叫 quant-app)
    sudo docker build -t quant-app .

    # 2. 后台运行容器
    # -d: 后台运行
    # -p 80:8000: 将服务器的 80 端口映射到容器的 8000 端口 (这样您直接访问 IP 也就不用输端口号了)
    # --restart always: 服务器重启后自动启动程序
    sudo docker run -d -p 80:8000 --restart always --name my-quant quant-app
    ```

### 第四步：访问
打开浏览器，输入您的服务器公网 IP 地址 (例如 `http://123.45.67.89`)，您应该就能看到面板了！

---

## 💡 常见问题 (FAQ)

**Q: 为什么不用阿里云或华为云？**
A: 也可以，但建议同样选择 **香港地域** 的轻量服务器。国内地域（如北京/上海）通常需要域名备案才能开启 HTTP 服务，且访问 Yahoo Finance 数据源可能会不稳定。

**Q: 如何更新代码？**
A: 本地修改代码后：
1. `scp` 上传覆盖文件。
2. 登录服务器执行：
   ```bash
   sudo docker stop my-quant
   sudo docker rm my-quant
   sudo docker build -t quant-app .
   sudo docker run -d -p 80:8000 --restart always --name my-quant quant-app
   ```

**Q: 这个 Dockerfile 有什么用？**
A: 它把您的 Python 环境依赖全部打包了。您不需要在服务器上一个个手动安装 `pip install ...`，也不用担心版本冲突，非常省心。
