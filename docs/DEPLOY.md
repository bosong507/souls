# 部署上线指南（电脑端 / 公网访问）

本系统是 **Flask 单体应用 + SQLite**，可以直接部署到支持 Python 或 Docker 的免费平台。
目标：拿到一个公网链接，HR / 面试官用手机点开就能看。

---

## 一、先选平台

| 方案 | 适合 | 免费额度 | 国内访问 | 冷启动 |
|---|---|---|---|---|
| **Render** | 想最快上线，不折腾 | 有（会休眠） | 一般，偏慢 | 约 30-60 秒 |
| **Docker 通用**（Sealos / ClawCloud / 自有服务器） | 想要国内访问快、数据可持久 | 各有免费额度 | 较好 | 快 |
| **PythonAnywhere** | 不接受容器化 | 有（每 3 个月续期） | 一般 | 较慢 |

> **关键提醒**：免费 PaaS 的文件系统大多是临时的，容器重启后 SQLite 数据会清空。
> 本项目已处理：设置 `SEED_ON_START=1`（默认值）后，每次启动都会自动建表并写入演示数据，
> 所以「累计浏览用户」等数字永远有值，不会出现空库。

---

## 二、方案 A：Render（最快，约 10 分钟）

### 步骤

1. **把仓库设为公开**（或用 GitHub 授权 Render 访问私有仓库）
   → <https://github.com/bosong507/souls/settings> → Danger Zone → Change visibility

2. 打开 <https://render.com>，用 **GitHub 账号**注册登录

3. 点 **New → Web Service** → 选择仓库 `souls`

4. 按下面填写：

   | 项 | 值 |
   |---|---|
   | Name | `virtual-holographic`（随意） |
   | Region | **Singapore**（离国内最近） |
   | Runtime | **Python 3** |
   | Build Command | `pip install -r house/requirements.txt` |
   | Start Command | `gunicorn -b 0.0.0.0:$PORT --preload -w 2 --threads 4 --timeout 120 --chdir house wsgi:app` |
   | Instance Type | **Free** |

5. 展开 **Advanced → Environment Variables**，添加：

   | Key | Value |
   |---|---|
   | `PYTHON_VERSION` | `3.12.7` |
   | `SEED_ON_START` | `1` |
   | `FLASK_DEBUG` | `False` |
   | `SECRET_KEY` | 随便一串长随机字符 |
   | `DIFY_BASE_URL` | `https://api.dify.ai`（或你自己的） |
   | `DIFY_API_KEY` | 你的 Dify Key（可不填） |
   | `DEEPSEEK_API_KEY` | 你的 DeepSeek Key（可不填） |

   > AI 相关的三项**不填也能跑**：3D 场景、登录、数据库、后台全部正常，
   > 只有 AI 问答会提示「AI服务暂时不可用」。

6. 点 **Create Web Service**，等 2-5 分钟构建完成，拿到地址：

   ```
   https://virtual-holographic-xxxx.onrender.com
   ```

7. 打开链接验证：首页能出地球 banner、累计浏览用户有数字、能进 3D 场景。

### 也可以用 Blueprint（更快）

仓库根目录已有 [`render.yaml`](../render.yaml)：
Render 控制台 → **New → Blueprint** → 选仓库 → 自动读取配置 → 点 Deploy。

### ⚠️ 免费实例会休眠，怎么应对

15 分钟没人访问就休眠，下次访问要等 30-60 秒冷启动。三个办法：

1. **面试前自己点开一次预热**（最简单，提前 2 分钟）
2. 用 <https://uptimerobot.com> 免费监控，每 10 分钟访问一次保活
3. 讲的时候主动说：「免费实例有冷启动，首屏稍等几秒」——反而显得懂行

---

## 三、方案 B：Docker 通用（国内访问更快）

仓库根目录已有 [`Dockerfile`](../Dockerfile)，任何支持 Docker 的平台都能直接跑：

```bash
docker build -t virtual-holo .
docker run -d -p 8000:8000 \
  -e SEED_ON_START=1 \
  -e SECRET_KEY=your-random-secret \
  -e DEEPSEEK_API_KEY=sk-xxxx \
  --name vholo virtual-holo
```

访问 `http://服务器IP:8000`。

可选平台：Sealos、ClawCloud、腾讯云轻量、阿里云 ECS（学生机便宜）。
若自己买服务器，记得开安全组放行对应端口。

---

## 四、方案 C：PythonAnywhere（不动容器）

1. 注册 <https://www.pythonanywhere.com>（免费版）
2. **Web → Add a new web app → Flask → Python 3.10**
3. 上传或用 `git clone https://github.com/bosong507/souls.git`
4. 在 **Web → WSGI configuration file** 里改：

   ```python
   import sys
   sys.path.insert(0, '/home/你的用户名/souls/house')
   from wsgi import app as application   # wsgi.py 会自动建库+写演示数据
   ```

5. 在 **Consoles → Bash** 里装依赖：

   ```bash
   pip install --user -r ~/souls/house/requirements.txt
   ```

6. 点 **Reload**，访问 `你的用户名.pythonanywhere.com`

> 免费版每 3 个月要在网站上点一次续期，否则会被停用。

---

## 五、上线前自检清单

- [ ] 仓库里没有 `.env`、没有 `*.db`（`git ls-files | grep -E '\.env$|\.db$'` 应无输出）
- [ ] 代码里没有硬编码 API Key（本项目已改为纯环境变量读取）
- [ ] `FLASK_DEBUG=False`（线上不能开调试模式）
- [ ] `SECRET_KEY` 是随机长字符串，不是默认值
- [ ] 打开首页能看到 3D banner，进场景后 FPS 面板有数字
- [ ] 手机浏览器打开布局正常（本项目已做响应式 + PWA）

---

## 六、常见问题

| 现象 | 原因 / 解决 |
|---|---|
| 构建失败 `No module named gunicorn` | Build Command 没装依赖，确认是 `pip install -r house/requirements.txt` |
| 启动报 `can't open file 'wsgi.py'` | Start Command 缺 `--chdir house` |
| 打开是 502 / 一直转圈 | 实例还在冷启动，等 30-60 秒；或看平台日志 |
| 页面能开但「累计浏览用户」是 0 | `SEED_ON_START` 没设成 `1` |
| 3D 场景黑屏 | 需要 WebGL；部分老旧手机浏览器不支持，换 Chrome |
| AI 提示「AI服务暂时不可用」 | 没配 AI 环境变量，或 Key 失效；不影响其他功能 |
| 重启后注册的账号没了 | 免费 PaaS 文件系统是临时的，SQLite 会重置。演示够用；要持久化请用 Docker + 挂载卷 |
