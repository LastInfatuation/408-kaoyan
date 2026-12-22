# 408 考研刷题平台

一个面向计算机考研 408（数据结构、计算机组成原理、操作系统、计算机网络）的在线刷题网站。
前后端分离：**Vue 3 + Vite + Element Plus + Pinia** 做前端，**Django + DRF + MySQL** 做后端。

> 这是项目早期的基础版本，只保留核心刷题功能，方便阅读和二次开发。

## 功能

- 邮箱注册 / 登录 / 找回密码（邮箱验证码）
- 408 四科题库，支持按科目、章节、难度、题型筛选
- 单选、多选、判断、填空四种题型，答完即时判分
- 题目解析、错题本、收藏夹、刷题记录
- 笔记本（Markdown 编辑与预览）
- 刷题榜、每日学习统计、意见反馈
- VIP 权限位（预留，不含支付）

## 目录结构

```
.
├── backend/                 Django 后端
│   ├── kaoyan_backend/      项目配置（settings / urls）
│   ├── users/               用户、邮箱验证码、VIP
│   ├── cs_questions/        科目、章节、题目、知识点、题集
│   ├── quiz/                答题记录、错题本、收藏、笔记、每日统计
│   ├── leaderboard/         刷题榜
│   ├── feedback/            意见反馈
│   ├── init_data.py         初始化四科与章节
│   └── seed_demo.py         写入 10 道示例题
└── frontend/                Vue 3 前端
    └── src/
        ├── api/             接口封装
        ├── components/      布局与公共组件
        ├── composables/     组合式函数
        ├── router/          路由
        ├── stores/          Pinia 状态
        ├── styles/          全局样式
        ├── utils/           常量与工具
        └── views/           页面
```

## 快速开始

### 1. 后端

要求：Python 3.11+、MySQL 8、Redis（可选）。

```bash
cd backend
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env              # 按需修改数据库、邮箱等配置
# 在 MySQL 中先建库：CREATE DATABASE kaoyan_quiz_db DEFAULT CHARSET utf8mb4;

python manage.py migrate
python init_data.py               # 初始化四门科目和章节
python seed_demo.py               # 写入 10 道示例题（可选）
python manage.py createsuperuser  # 创建后台管理员（可选）
python manage.py runserver
```

后端默认运行在 `http://127.0.0.1:8000`，管理后台在 `/admin/`。

### 2. 前端

要求：Node.js 18+。

```bash
cd frontend
npm install
npm run dev
```

打开 `http://localhost:5173`。开发服务器会把 `/api` 代理到 `http://127.0.0.1:8000`（见 `vite.config.js`）。

### 3. 生产构建

```bash
cd frontend
npm run build          # 产物在 dist/
```

把 `dist/` 交给 Nginx 等静态服务器，并将 `/api/` 反向代理到后端即可。

## 环境变量

后端配置见 `backend/.env.example`：

| 变量 | 说明 |
| --- | --- |
| `SECRET_KEY` | Django 密钥，部署时务必改成随机串 |
| `DEBUG` | 开发为 `True`，生产改为 `False` |
| `ALLOWED_HOSTS` | 允许的域名，逗号分隔 |
| `DB_NAME` / `DB_USER` / `DB_PASSWORD` / `DB_HOST` / `DB_PORT` | MySQL 连接 |
| `REDIS_URL` | Redis 地址；不可用时自动降级为内存缓存 |
| `EMAIL_HOST` / `EMAIL_PORT` / `EMAIL_USE_TLS` / `EMAIL_HOST_USER` / `EMAIL_HOST_PASSWORD` / `EMAIL_FROM_NAME` | 发送邮箱验证码的 SMTP 配置 |
| `WECHAT_APPID` / `WECHAT_SECRET` | 微信登录（可选） |

## 说明

- 仓库内只带 10 道自编示例题，不包含任何真题题库数据。题目可在 Django Admin 中录入，或参考 `seed_demo.py` 自行编写导入脚本。
- 本项目仅用于学习交流，请勿用于商业用途（如涉及第三方题目内容请自行取得授权）。

## License

[MIT](./LICENSE)
