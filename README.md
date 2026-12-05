# 虚拟全息系统（沉浸式智能体验系统）

> 一个基于 **Web3D（Three.js）+ 大语言模型** 的沉浸式虚拟场景体验系统：用户无需安装任何客户端，用浏览器即可进入可交互的 3D 虚拟场景，并在场景内唤起 AI 助手；后台配套完整的用户体系、数据仪表盘与管理面板。

**一句话技术本质**：把「三维可视化」与「大语言模型」两个能力，收敛到一个轻量 Flask 单体应用中，实现 **零安装、跨终端、可离线** 的沉浸式体验。

---

## 界面预览

以下为系统在 **Android 手机本地运行（Termux + PWA 全屏模式）** 下的真实截图，
非设计稿、非 mockup：

<p align="center">
  <img src="docs/screenshots/01-home.jpg" width="30%" alt="首页" />
  <img src="docs/screenshots/02-scene-3d.jpg" width="30%" alt="3D 场景" />
  <img src="docs/screenshots/03-login.jpg" width="30%" alt="登录页" />
</p>

<p align="center">
  <sub>左：首页（累计浏览用户为数据库真实值）　中：3D 场景（实时 FPS 69 / 渲染 15ms）　右：登录页（登录 / 注册双标签）</sub>
</p>

> 说明：截图由手机端 1260×2800 原图压缩而来。系统同样支持桌面浏览器，布局自适应。

---

## 目录

- [一、项目简介](#一项目简介)
- [二、系统架构](#二系统架构)
- [三、技术栈](#三技术栈)
- [四、功能模块](#四功能模块)
- [五、数据库设计](#五数据库设计)
- [六、核心优势](#六核心优势)
- [七、创新点](#七创新点)
- [八、技术难点与解决方案](#八技术难点与解决方案)
- [九、代码规模与项目结构](#九代码规模与项目结构)
- [十、快速开始](#十快速开始)
- [十一、数据库维护工具](#十一数据库维护工具)
- [十二、后续可完善方向](#十二后续可完善方向)
- [十三、答辩要点](#十三答辩要点)
- [十四、版本控制](#十四版本控制)
- [十五、许可证](#十五许可证)

---

## 一、项目简介

### 1.1 定位

传统 Web 系统以「二维页面 + 表单」为主要交互形态，缺乏空间感与沉浸感；而 Unity/UE 等方案又需要安装客户端，分发成本高。本项目在这两者之间取一个平衡点：

**用浏览器原生 WebGL 承载 3D 场景，用大模型承载语义交互，用 PWA 补齐"类原生应用"的体验。**

### 1.2 解决的核心问题

| 问题 | 本项目的解法 |
|---|---|
| 3D 体验需要装客户端，分发困难 | 纯浏览器 WebGL，扫码即用；PWA 可"添加到主屏幕" |
| 3D 场景资源包体积大、加载慢 | **场景全部程序化生成**（代码生成建筑/星球/植被），不依赖外部模型文件 |
| 3D 展示与 AI 问答是两个割裂产品 | 场景内嵌入 AI 助手面板，形成「沉浸 + 语义」一条链路 |
| 单一 AI 服务商故障即系统不可用 | Dify 主通道 → DeepSeek 兜底的分层降级网关 |
| 网络不稳定导致体验中断 | Service Worker 离线缓存（Cache-First） |

---

## 二、系统架构

```
┌──────────────────────────────────────────────────────────────┐
│  表现层（浏览器 / 手机 / PWA）                                  │
│  ├─ Three.js 0.132.2 渲染 4 个 3D 场景（WebGL）                │
│  ├─ 原生 JavaScript ES Module + importmap 模块化加载           │
│  └─ PWA（manifest.json + Service Worker：可安装、可离线）        │
├──────────────────────────────────────────────────────────────┤
│  应用层（Flask，32 个路由）                                     │
│  ├─ 用户体系：注册 / 登录 / 个人资料 / 权限装饰器                │
│  ├─ 场景服务：4 个场景路由 + 场景探索 + 三维检索                 │
│  ├─ AI 服务：Dify 主通道 → DeepSeek 兜底（分层降级网关）         │
│  └─ 数据服务：数据仪表盘统计 + 后台用户 CRUD                    │
├──────────────────────────────────────────────────────────────┤
│  数据层（SQLite，外键约束开启）                                  │
│  └─ users / user_info / login_records + 视图 + 17 个索引        │
└──────────────────────────────────────────────────────────────┘
```

### 技术选型理由

| 选型 | 备选 | 选择理由 |
|---|---|---|
| **Three.js 0.132.2** | Unity / UE / Babylon.js | 纯浏览器运行，免安装免下载；包体积可控，适合现场演示与远程答辩 |
| **Flask** | Django / FastAPI | 单体轻量、路由直白；毕设规模下 Django 的 ORM/Admin 是负担 |
| **SQLite** | MySQL / PostgreSQL | 零配置、单文件、随项目走；换电脑拷一个 `.db` 即可运行，答辩现场不会因环境问题翻车 |
| **原生 JS ES Module** | Vue / React | 无需构建工具链，`importmap` 直接加载；降低部署复杂度 |
| **Dify + DeepSeek 双通道** | 单一提供商 | 避免单点故障，任一通道异常自动降级 |

---

## 三、技术栈

| 层次 | 技术 | 版本 / 说明 |
|---|---|---|
| 后端框架 | Flask | `requirements.txt` 锁定 3.0.0；开发环境实测 2.3.3 亦可运行 |
| 运行环境 | Python | 3.12.8 |
| 数据库 | SQLite | 3.47.0，单文件，外键约束已开启 |
| 3D 渲染 | Three.js | 0.132.2（WebGL + OrbitControls） |
| 前端 | HTML5 / CSS3 / 原生 JavaScript | ES Module + importmap |
| AI 服务 | Dify（对话型 / 工作流型）+ DeepSeek API | 分层降级 |
| 密码安全 | Werkzeug Security | `pbkdf2:sha256:600000` |
| PWA | manifest.json + Service Worker | Cache-First 缓存策略 |
| 数据库管理 | Navicat / SQLite 命令行 | 结构由 `schema.sql` 统一管理 |

**Python 依赖**（[requirements.txt](house/requirements.txt)）：

```
Flask==3.0.0
Werkzeug==3.0.1
requests==2.31.0
python-dotenv==1.0.1
```

---

## 四、功能模块

### 4.1 3D 虚拟场景（系统核心）

四个场景**全部用代码程序化生成**，不依赖 `.glb/.obj` 等外部 3D 模型资产，因此加载极快：

| 场景 | 路由 | 实现文件 | 程序化生成的内容 |
|---|---|---|---|
| 基础场景 | `/base_scene` | `static/js/scene.js` | 几何体组合、OrbitControls 轨道控制、性能面板 |
| **城市场景** | `/city_scene` | `static/js/city-scene.js`（219 行） | 反光柏油地面、科技感网格线、**摩天大楼群（积木式堆叠 + 随机发光窗户 + 楼顶光柱天线）**、双色车流光带、霓虹点光源、雾效 |
| **自然场景** | `/nature_scene` | `static/js/nature-scene.js`（284 行） | 分层雾效氛围、优化后的灯光系统、地形与植被 |
| **太空场景** | `/space_scene` | `static/js/space-scene.js`（240 行） | Low Poly 星球地表、**半透明大气层辉光**、星球自转、**小行星带公转** |

**场景控制面板**（真实实现，非占位 UI）：

- **实时性能监控**：FPS、对象数、JS 堆内存（`performance.memory`）、渲染耗时（`performance.now()`）
- **重置视角**：`camera.position` 复位 + `controls.reset()`
- **线框模式切换**：遍历物体材质切换 `material.wireframe`
- **一键截图导出**：`renderer.domElement.toDataURL()` → 下载 PNG

### 4.2 AI 智能交互（技术含量最高）

[ai_service.py](house/ai_service.py)（279 行）是一个**带分层降级与 Prompt 工程**的 AI 网关：

```
用户提问
   ↓
① 预处理：寒暄识别 + 简短回答指令
   ↓
② 主通道 Dify（chat-messages 对话型 / workflows/run 工作流型，双模式）
   ↓ 失败或未配置 Key
③ 兜底 DeepSeek API
   ↓ 仍失败
④ 返回用户可读的错误提示（不抛裸异常，不返回 500）
```

**三个关键设计**：

1. **返回值语义化**：三层调用统一用 `None` 表示「本层失败、可降级」，把失败处理从嵌套 `try/except` 中解放出来，降级判断变成扁平的线性逻辑。
2. **寒暄识别**（`_is_greeting_or_smalltalk`）：正则 + 长度阈值 + 问句标记三重判断，避免「你好」被专业问答型 Prompt 误伤，自动追加"请自然回应、不要拒答"的引导。
3. **超时分级**：对话型 `(5s 连接, 15s 读取)`；工作流型可配置 `(15s, 300s)` —— 因为等大模型推理的耗时差异巨大。

### 4.3 用户体系与权限

- 密码使用 **Werkzeug 哈希**（`pbkdf2:sha256:600000`）存储，**绝不存明文**
- 装饰器 `@login_required` / `@admin_required` 实现路由级权限控制
- **服务端二次校验**：前端 JS 校验可被绕过，后端用正则再校验一次（用户名、邮箱、手机号、密码强度）
- **开放重定向防护**（`_safe_next_url`）：`next` 参数只允许站内相对路径，防钓鱼跳转
- **三种登录方式**：用户名 / 邮箱 / 手机号
- **中文用户名支持**：正则 `[\u4e00-\u9fa5A-Za-z0-9_]{2,20}`，前后端规则统一

### 4.4 后台管理

| 路由 | 功能 |
|---|---|
| `/admin` | 数据概览、用户列表（user_info 表）、已注册用户（users 表）、登录统计，**两表独立分页** |
| `/admin/add_user` | 添加用户（含前端校验与服务端校验） |
| `/admin/edit_user/<id>` | 编辑用户（密码留空则不修改） |
| `/admin/delete_user/<id>` | 删除用户（有防自删保护） |

### 4.5 数据可视化仪表盘

[dashboard.html](house/templates/dashboard.html) —— **全部读取真实数据库**，无硬编码假数据：

- 注册用户总数 / 活跃用户 / 今日登录 / 最近登录时间
- 近 7 天登录趋势（SVG 渐变面积折线图 + 悬停提示）
- 近 14 天新增用户柱状图（日期序列自动补零，保证图表不错位）
- 城市分布、登录方式分布
- 系统信息：数据库大小、服务运行时长、Python/Flask 版本、各表行数
- 系统通知：依据真实状态动态生成（如 user_info 与 users 数据量不一致时给出告警）

### 4.6 内容检索

`/search?q=关键词` 支持**三个维度联动检索**：

- `users` 表（用户名 / 邮箱模糊匹配）
- `user_info` 表（用户资料）
- `scenes` 场景关键词映射（搜「城市」直接给出城市场景入口）

### 4.7 PWA 与离线能力

- `manifest.json`：可安装到桌面/主屏幕，`display: standalone` 隐藏浏览器地址栏
- `sw.js`：**Cache-First 缓存策略** + 版本化缓存名 + 激活时自动清理旧缓存
- `network-check.js`：监听 `online/offline` 事件，场景内状态灯实时反馈网络状况

---

## 五、数据库设计

### 5.1 E-R 关系

```
users (20 字段)  ──┐
  ├ 账号：username / email / phone / password_hash
  ├ 资料：nickname / real_name / gender / birthday / avatar
  │        / province / city / remark
  ├ 权限：is_admin（1管理员/0普通） / status（1正常/0禁用）
  └ 统计：last_login_at / last_login_ip / login_count
                    │ 1
                    ├──────────── N  login_records (9 字段)
                    │                  登录流水：login_city / login_time /
                    │                  ip_address / login_type / device / status
                    │
                    │ 1
                    └──────────── 1  user_info (8 字段)
                                       通过 user_id 外键关联，供首页搜索与后台列表使用
```

### 5.2 表结构

**`users`（用户主表，20 字段）**

| 字段 | 类型 | 说明 |
|---|---|---|
| `id` | INTEGER PK | 自增主键 |
| `username` | VARCHAR(50) UNIQUE | 用户名（登录用，支持中文） |
| `email` | VARCHAR(100) UNIQUE | 电子邮箱 |
| `phone` | VARCHAR(20) | 手机号（选填，条件唯一索引） |
| `password_hash` | VARCHAR(255) | 密码哈希（Werkzeug 生成） |
| `nickname` / `real_name` | VARCHAR(50) | 昵称 / 真实姓名 |
| `gender` | VARCHAR(10) | male / female / secret |
| `birthday` | DATE | 生日 |
| `avatar` | VARCHAR(255) | 头像路径 |
| `province` / `city` | VARCHAR(50) | 所在省市 |
| `remark` | VARCHAR(255) | 个性签名 |
| `is_admin` | INTEGER | 1 管理员 / 0 普通用户 |
| `status` | INTEGER | 1 正常 / 0 禁用 |
| `last_login_at` / `last_login_ip` | DATETIME / VARCHAR(45) | 最后登录时间 / IP |
| `login_count` | INTEGER | 累计登录次数 |
| `created_at` / `updated_at` | DATETIME | 注册 / 更新时间 |

**`login_records`（登录流水，9 字段）**

| 字段 | 说明 |
|---|---|
| `id` / `user_id` | 主键 / 外键 → `users.id` |
| `login_city` | 登录城市（仪表盘城市分布数据源） |
| `login_time` | 登录时间 |
| `ip_address` | IP 地址 |
| `login_type` | 登录方式：username / email / phone |
| `device` | User-Agent 摘要 |
| `status` | 1 成功 / 0 失败 |
| `session_id` | 会话标识 |

**`user_info`（用户信息表，8 字段）**

`id` / `username`(UNIQUE) / `email` / `user_id`(外键) / `nickname` / `status` / `created_at` / `updated_at`

### 5.3 索引与视图

- **17 个索引**，其中包含：
  - `phone` 的**条件唯一索引**：`WHERE phone IS NOT NULL AND phone <> ''` —— 解决「手机号选填，但填了必须唯一」的经典问题
  - 复合索引 `(user_id, login_time)` —— 优化「某用户最近登录」类查询
- **视图 `user_login_stats`**：把「用户 → 城市 → 登录次数 → 最后登录」的聚合逻辑固化在数据库层

### 5.4 结构管理方式

表结构定义**唯一来源**为 [schema.sql](house/schema.sql)（从真实数据库导出，保证代码与库结构一致）。程序启动时执行 SQL 文件，而非在 Python 里拼建表字符串——避免"代码里的表结构"和"脚本里的表结构"长期不一致。

---

## 六、核心优势

| # | 优势 | 具体体现 |
|---|---|---|
| 1 | **零安装、跨终端** | 纯浏览器 WebGL，手机扫码即用；PWA 可添加到主屏幕，体验接近原生 App |
| 2 | **可离线运行** | Service Worker Cache-First 策略 + 版本化缓存，断网仍可进入已缓存场景 |
| 3 | **AI 高可用** | Dify/DeepSeek 双通道 + 分层降级，任一通道故障系统不崩，只降级不报错 |
| 4 | **程序化 3D，加载快** | 不依赖外部模型文件，几何体全部代码生成，首屏无大文件下载等待 |
| 5 | **真实数据驱动** | 仪表盘/用户体系/登录统计全部读真实库；`user_info` 与 `users` 通过外键联动而非各存一份 |
| 6 | **安全意识到位** | 密码哈希 + 路由装饰器 + 服务端二次校验 + 开放重定向防护 + 外键约束 |
| 7 | **可维护性** | SQL 结构与 Python 代码解耦；迁移/优化脚本齐备，幂等可重复执行 |

---

## 七、创新点

### 创新点 1：把「3D 沉浸场景」与「大模型对话」打通成一条链路

传统方案中 3D 展示与 AI 问答是两个割裂的产品。本系统在场景内嵌入 AI 助手悬浮面板，用户在虚拟场景中思考时可直接输入问题，系统把问题传递给 AI 继续对话。**空间沉浸感与语义交互被串成一条链路**，这是"沉浸式"区别于普通网页的核心差异。

### 创新点 2：AI 网关的「分层降级 + 双模式适配」架构

```
ask_openai()                    # 统一对外入口
  ├─ Dify chat-messages         # 对话/助手型应用
  ├─ Dify workflows/run         # 工作流型应用（同一套 BaseURL + Key）
  └─ DeepSeek chat              # 兜底
```

关键设计：`ask_dify_*` 统一用 `None` 表示「本层失败、可降级」，把失败处理从三层嵌套的 `try/except` 中解放出来。**更换任意大模型厂商，只需修改 `config.py` 和环境变量，业务代码零改动。**

### 创新点 3：面向"推理模型"的 Prompt 预处理层

DeepSeek-R1 这类推理模型会输出思考过程、响应慢。系统在网关层做了两件事：

- **寒暄识别**：`你好/在吗/hi` 等输入自动追加"用一两句自然中文直接回应，不要拒答"的引导
- **简短回答指令**：自动追加"直接给最终回答，约 200 字内，不输出思考过程"

**创新性在于：这不是在业务代码里散落拼接字符串，而是把 Prompt 策略做成独立的预处理层** `_prepare_query()`，可开关（`DIFY_BRIEF_REPLY`）、可测试、可替换。

### 创新点 4：程序化场景生成 + 运行时性能可观测

不下载任何 3D 模型，靠代码按规则生成城市（积木堆叠建筑、随机窗户、流动车灯）与太空（自转星球、公转小行星带）。

更重要的是：系统把**帧率、JS 堆内存、渲染耗时做成了用户可见的实时面板**。多数 Web3D 项目只关心"能不能转"，本系统把**"转得流不流畅"也变成可观测指标**——这是工程成熟度的体现。

### 创新点 5：数据库结构与业务代码解耦的「脚本化建库」

多数毕设把建表 SQL 硬编码在 `init_db()` 里，导致代码与真实库结构逐渐不一致。本项目的做法：

- 结构定义唯一来源：`schema.sql`（`IF NOT EXISTS`，可重复执行）
- 程序启动时执行 SQL 文件，而非拼字符串
- 配套迁移脚本（`ALTER TABLE`，不重建表、不丢数据）与幂等设计（`INSERT OR IGNORE`）
- **价值**：答辩现场换一台电脑，`python init_database.py --seed` 一条命令重建完整可用数据库

---

## 八、技术难点与解决方案

| 难点 | 解决方案 |
|---|---|
| 3D 场景性能 | 限制几何体数量；分层光照（环境光 + 平行光 + 点光源）；`setPixelRatio` 适配高清屏；`requestAnimationFrame` 统一驱动动画 |
| 大模型响应慢 / 超时 | 分级超时（对话 15s / 工作流 300s）+ 简短回答指令 + 双通道降级 |
| 手机端访问 | `host='0.0.0.0'` 监听局域网 + 启动时自动探测本机 IP 并打印手机访问地址 |
| 密码安全 | Werkzeug 哈希（600000 轮 pbkdf2）+ 服务端二次校验 |
| 中文用户名 | 正则 `[\u4e00-\u9fa5A-Za-z0-9_]{2,20}`，前后端规则统一 |
| 数据一致性 | 外键约束（`PRAGMA foreign_keys = ON`）+ `user_id` 关联 + 注册/改资料时两表同步更新 |
| 图表缺失日期错位 | 后端 `_zero_filled_series()` 对连续日期序列补零 |

---

## 九、代码规模与项目结构

### 9.1 代码规模

| 类别 | 规模 |
|---|---|
| Python | 1,832 行（8 个文件） |
| HTML（Jinja2 模板） | 7,263 行（21 个模板） |
| JavaScript | 995 行（6 个文件） |
| CSS | 1,481 行 |
| **合计** | **约 11.6k 行（不含 vendor 第三方库）** |
| 路由 | 32 个 |

### 9.2 目录结构

```
虚拟全息/
├── README.md
├── .gitignore
├── .gitattributes                  # 换行符统一（保证 .sh 在 Linux/Android 上可执行）
├── Dockerfile                      # 生产镜像（Gunicorn）
├── .dockerignore
├── render.yaml                     # Render 一键部署蓝图
├── tests/
│   └── test_dashboard_utils.py     # 单元测试（图表宽度计算）
├── docs/
│   ├── screenshots/                # README 用的界面截图
│   └── DEPLOY.md                   # 部署上线指南
├── termux_shortcuts/               # 手机 Termux 一键启动脚本（配合 Termux:Widget）
│   ├── 启动虚拟全息.sh
│   └── 停止虚拟全息.sh
└── house/                          # 主应用目录
    ├── app.py                      # Flask 主应用（路由 / 业务逻辑）
    ├── ai_service.py               # AI 网关：Dify + DeepSeek 分层降级
    ├── config.py                   # 配置（环境变量优先）
    ├── settings.py                 # 简易配置
    ├── dashboard_utils.py          # 仪表盘工具
    ├── requirements.txt
    │
    ├── schema.sql                  # ★ 数据库结构（唯一来源，可重复执行）
    ├── seed_data.sql               # ★ 种子数据：仅管理员账号 + 其登录记录
    ├── init_database.py            # ★ 建库工具：--check / --seed / --rebuild
    ├── migrate_user_table.py       # ★ 表结构迁移（ALTER TABLE，不丢数据）
    ├── optimize_tables.py          # ★ 索引与字段优化
    ├── house.sql                   # 历史建表脚本（保留参考）
    ├── database.db                 # SQLite 数据库（不入版本库）
    │
    ├── templates/                  # 21 个 Jinja2 模板
    │   ├── index.html              # 首页
    │   ├── login.html              # 登录 / 注册（双标签页）
    │   ├── profile.html            # 个人资料（含修改用户名/密码）
    │   ├── dashboard.html          # 数据仪表盘
    │   ├── backend_admin.html      # 后台管理
    │   ├── add_user.html           # 添加用户
    │   ├── edit_user.html          # 编辑用户
    │   ├── base_scene.html         # 基础 3D 场景
    │   ├── city_scene.html         # 城市 3D 场景
    │   ├── nature_scene.html       # 自然 3D 场景
    │   ├── space_scene.html        # 太空 3D 场景
    │   ├── scene_explore.html      # 场景探索（场景选择页）
    │   ├── ai_interaction.html     # AI 交互页
    │   ├── search.html             # 搜索结果页
    │   └── about/help/contact/terms.html
    │
    ├── static/
    │   ├── js/
    │   │   ├── scene.js            # 基础场景（Three.js）
    │   │   ├── city-scene.js       # 城市场景（程序化生成建筑群）
    │   │   ├── nature-scene.js     # 自然场景
    │   │   ├── space-scene.js      # 太空场景（自转星球 + 小行星带）
    │   │   ├── network-check.js    # 网络状态检测
    │   │   └── script.js
    │   ├── css/                    # styles.css / dashboard.css
    │   ├── img/                    # banner / logo
    │   ├── vendor/                 # 第三方库（FontAwesome / Bootstrap / jQuery / ECharts）
    │   ├── manifest.json           # PWA 清单
    │   └── sw.js                   # Service Worker（离线缓存）
    └── .venv/                      # 虚拟环境（不入版本库）
```

> 开发过程中的历史重构版本未收录在本仓库，**当前唯一主版本是 `house/`**。

---

## 十、快速开始

### 10.1 环境要求

- Python 3.9+（开发环境实测 3.12.8）
- pip

### 10.2 安装依赖

```bash
cd house
pip install -r requirements.txt
```

### 10.3 配置环境变量

先复制配置模板，再填入自己的值（`.env` 已被 `.gitignore` 排除，不会提交）：

```bash
cd house
cp .env.example .env
```

`.env.example` 里是全部可配置项，最少只需要填 AI 通道：

```ini
# Flask 应用密钥（生产环境必须改为强随机值）
SECRET_KEY=change_me_to_a_random_string

# ===== AI 通道：二选一或同时配置 =====
# 方式 A：Dify（主通道，支持 chat / workflow 两种模式）
DIFY_BASE_URL=https://api.dify.ai
DIFY_API_KEY=app-xxxxxxxxxxxxxxxx
DIFY_API_MODE=chat

# 方式 B：DeepSeek（兜底通道，Dify 不可用时自动启用；留空则只走 Dify）
DEEPSEEK_API_KEY=sk-xxxxxxxxxxxxxxxx
```

> AI 通道**留空项目也能正常启动**：3D 场景、登录、数据库、后台管理全部可用，
> 仅 AI 问答会提示「AI服务暂时不可用」。

配置优先级：`环境变量` > `.env` 文件 > `config.py` 默认值。

### 10.4 初始化数据库

```bash
python init_database.py --seed     # 建表 + 导入演示数据（推荐首次使用）
```

### 10.5 启动

```bash
python app.py
```

启动后终端会打印访问地址：

```
==================================================
沉浸式智能体验系统已启动！
==================================================
手机访问地址: http://192.168.x.x:5000     ← 同一 WiFi 下手机可直接访问
本地访问地址: http://localhost:5000
==================================================
```

### 10.6 管理员账号

| 用户名 | 密码 | 角色 |
|---|---|---|
| `songbo` | `123456` | 管理员 |
| `1` | `123456` | 管理员 |
| `admin` | `123456` | 管理员 |

> 种子数据（`seed_data.sql`）**只包含上述 3 个管理员账号及其登录记录**，
> 不含任何演示用户；密码哈希由 `werkzeug.security.generate_password_hash()` 真实生成，可正常登录。
>
> **部署到公网前请务必修改默认密码**，否则任何人都能用 `admin / 123456` 进入后台管理。
> 修改方式：登录后进「个人资料 → 修改密码」，或执行
> `python -c "from werkzeug.security import generate_password_hash as h; print(h('你的新密码'))"` 后更新 `password_hash`。
>
> 注意：`house.sql` 里遗留的 `$2b$12$...` bcrypt 示例数据**无法通过校验**，仅作占位；需要可登录的账号请使用 `init_database.py --seed` 导入的种子数据。

### 10.7 部署到公网

项目已备好生产化配置，可直接部署成公网链接：

| 文件 | 作用 |
|---|---|
| `house/wsgi.py` | 生产入口，首次启动自动建库并写入演示数据 |
| `Dockerfile` | 生产镜像，Gunicorn 启动 |
| `render.yaml` | Render 一键部署蓝图 |

最快路径（Render 免费版，约 10 分钟）：

```
Build Command:  pip install -r house/requirements.txt
Start Command:  gunicorn -b 0.0.0.0:$PORT --preload -w 2 --threads 4 --timeout 120 --chdir house wsgi:app
环境变量:        SEED_ON_START=1   FLASK_DEBUG=False
```

完整步骤、国内访问更快的 Docker 方案、上线自检清单和常见问题见
**[docs/DEPLOY.md](docs/DEPLOY.md)**。

> 免费实例有 30-60 秒冷启动，演示前先自己访问一次预热即可。

---

## 十一、数据库维护工具

| 命令 | 作用 |
|---|---|
| `python init_database.py --check` | 只检查当前数据库结构与数据完整性，**不做任何修改** |
| `python init_database.py` | 执行 `schema.sql` 建结构（保留已有数据） |
| `python init_database.py --seed` | 建结构 + 导入 `seed_data.sql` 演示数据 |
| `python init_database.py --rebuild` | **重建数据库**（会先自动备份为 `database.db.<时间戳>.bak`） |
| `python migrate_user_table.py` | 迁移 users 表新字段（`ALTER TABLE`，不重建、不丢数据） |
| `python migrate_user_table.py --dry-run` | 预览将要执行的迁移语句 |
| `python optimize_tables.py` | 补充索引与字段优化（幂等，可重复执行） |

**安全设计**：所有脚本执行前自动备份；SQL 使用 `IF NOT EXISTS` / `INSERT OR IGNORE`，可重复执行不报错、不删数据。

---

## 十二、后续可完善方向

### 功能待完善

| 项目 | 现状 | 计划 |
|---|---|---|
| 场景内 AI 问题传递 | 场景内输入后跳转 `/ai_interaction?q=...`，但 `ai_interaction()` 路由未把 `q` 传给模板，问题不会被预填 | 在路由中读取 `q` 并回填到输入框 |
| VR 模式 | 场景控制面板有「VR 模式」按钮，但未绑定 WebXR 实现 | 接入 `renderer.xr.enable = true` 与 VR 控制器 |
| AI 对话上下文 | 每次提问独立，无历史记忆 | 引入会话 ID 与多轮 message 数组 |
| 3D 资产 | 全部程序化生成，缺乏真实模型 | 补充 GLTF/GLB 模型加载能力 |
| 自动化测试 | `tests/` 仅 1 个单元测试文件 | 补充路由测试、权限测试、AI 降级测试 |

### 架构演进方向

- **数据库**：SQLite 并发能力有限，多用户高并发场景可迁移至 PostgreSQL/MySQL。迁移路径已预留：连接封装在 `get_db_connection()` 单点、SQL 全部参数化、结构定义在 `schema.sql`
- **AI 服务**：可增加结果缓存（相同问题复用回答）与多模型路由（按问题类型选模型）
- **部署**：可用 Gunicorn + Nginx 替代 Flask 开发服务器，启用 HTTPS

---

## 十三、答辩要点

<details>
<summary><b>Q1：为什么不用 Unity 做 3D？</b></summary>

Web 端零安装是核心需求。答辩现场需要让评委用自己的手机或电脑直接打开演示，Unity 需要打包 APK 或安装客户端，还涉及跨平台适配。Three.js 使用浏览器原生 WebGL，扫码即用；且程序化生成几何体让首屏加载控制在秒级。
</details>

<details>
<summary><b>Q2：创新点到底创新在哪？</b></summary>

三点：①**场景与 AI 的链路打通**，不是两个割裂模块；②**AI 网关的分层降级架构**，`None` 语义统一了降级判断，换厂商只改配置；③**Prompt 预处理层**，把寒暄识别和简短回答策略做成独立可开关的层，而非散落在业务代码中。
</details>

<details>
<summary><b>Q3：数据是真实的还是假的？</b></summary>

全部真实。仪表盘的城市分布来自 `login_records` 聚合，登录方式分布用 `login_type` 字段统计，系统信息里的数据库大小由 `os.path.getsize()` 实时读取，服务运行时长是进程启动时间差。早期版本确有硬编码假数据，已全部替换为真实数据源。
</details>

<details>
<summary><b>Q4：用户量大了怎么办？</b></summary>

当前 SQLite 单文件适合毕设规模。扩展路径已预留：数据库连接封装在 `get_db_connection()` 单点、SQL 全部参数化、结构定义在 `schema.sql`，迁移到 PostgreSQL 只需改连接串和少量方言（如 `AUTOINCREMENT` → `SERIAL`）。索引已建全（17 个，含复合索引 `(user_id, login_time)`）。
</details>

<details>
<summary><b>Q5：怎么保证 AI 不会挂？</b></summary>

双通道分层降级。Dify 为主通道（支持对话型与工作流型两种模式），未配置 Key 或请求异常时自动降级到 DeepSeek，两者都失败时返回用户可读提示而非抛 500。每层失败都用 `None` 表示，判断逻辑扁平，不会出现异常层层穿透。
</details>

<details>
<summary><b>Q6：为什么不存明文密码 / 为什么不用 MD5？</b></summary>

MD5 已被证明不适合密码存储（计算太快、易被彩虹表破解）。项目使用 Werkzeug 的 `generate_password_hash()`，默认 `pbkdf2:sha256:600000`——60 万轮迭代，显著增加暴力破解成本，且每条密码带独立随机盐，相同密码哈希结果也不同。
</details>

---

## 十四、版本控制

仓库地址：<https://github.com/bosong507/souls>

### 在 PyCharm 里提交（只提交，不推送）

1. 左侧工具窗口点 **「提交」**，或按 `Ctrl+K`（只有改动过的文件才会出现在这里，空列表属正常）
2. 勾选要提交的文件，填写提交说明，点 **「提交」**
3. ⚠️ 不要勾 **「修正提交 (Amend commit)」**；点 **「提交」** 而非 **「提交并推送」**

### 命令行完整流程

```bash
git add -A            # 暂存所有改动
git commit -m "说明"  # 提交到本地仓库
git push              # 推送到 GitHub
```

### 不会进入仓库的内容

`.venv/`、`__pycache__/`、`.idea/`、`*.db`、`*.db.*.bak`、`.env` 等已在 `.gitignore` 中排除。

---

## 十五、许可证

本项目仅供学习和研究使用。
