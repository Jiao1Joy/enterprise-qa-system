# 企业内部知识库问答系统

基于LangChain的RAG（检索增强生成）企业内部知识库问答Agent系统，适合入门学习使用。

## 项目结构

```
Agent_QA/
├── server/                     # 后端Python Flask项目
│   ├── app/
│   │   ├── __init__.py        # Flask应用初始化
│   │   ├── models/            # 数据模型
│   │   │   ├── __init__.py
│   │   │   └── models.py      # ORM模型定义
│   │   ├── routes/            # API路由
│   │   │   ├── __init__.py
│   │   │   ├── auth.py        # 认证相关API
│   │   │   ├── chat.py        # 问答相关API
│   │   │   ├── document.py    # 文档管理API
│   │   │   └── admin.py       # 管理员API
│   │   ├── services/          # 业务逻辑
│   │   │   ├── __init__.py
│   │   │   └── rag_service.py # RAG核心服务
│   │   └── utils/             # 工具函数
│   │       ├── __init__.py
│   │       ├── auth.py        # 认证工具
│   │       └── helpers.py     # 辅助函数
│   ├── config/
│   │   ├── __init__.py
│   │   ├── config.py          # 配置文件
│   │   └── init_db.sql        # 数据库初始化脚本
│   ├── uploads/               # 上传文件目录
│   ├── chroma_db/             # Chroma向量数据库
│   ├── requirements.txt       # Python依赖
│   └── run.py                 # 启动入口
│
└── client/                    # 前端Vue3项目
    ├── src/
    │   ├── api/               # API接口
    │   ├── assets/            # 静态资源
    │   ├── components/        # 公共组件
    │   ├── router/            # 路由配置
    │   ├── store/             # 状态管理
    │   └── views/             # 页面组件
    │       └── admin/         # 管理员页面
    ├── index.html
    ├── package.json
    └── vite.config.js
```

## 技术栈

### 后端
- Python 3.9+
- Flask 3.0 - Web框架
- SQLAlchemy - ORM
- LangChain - RAG框架
- Chroma - 向量数据库
- Ollama - 本地大模型服务

### 前端
- Vue 3 - 前端框架
- Vue Router - 路由管理
- Pinia - 状态管理
- Element Plus - UI组件库
- ECharts - 图表库
- Axios - HTTP请求

### 数据库
- MySQL 8.0

## 环境要求

1. Python 3.9+
2. Node.js 18+
3. MySQL 8.0 (端口3308)
4. Ollama (运行本地大模型)

## 安装部署

### 1. 安装Ollama并下载模型

```bash
# 安装Ollama (参考 https://ollama.ai)

# 下载LLM模型
ollama pull qwen2.5:7b-instruct

# 下载嵌入模型
ollama pull nomic-embed-text:latest

# 启动Ollama服务
ollama serve
```

### 2. 初始化数据库

```bash
# 登录MySQL (端口3308)
mysql -u root -p -P 3308

# 执行初始化脚本
source Agent_QA/server/config/init_db.sql
```

### 3. 安装后端依赖

```bash
cd Agent_QA/server

# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

### 4. 配置环境变量 (可选)

在 `server` 目录下创建 `.env` 文件：

```env
MYSQL_HOST=localhost
MYSQL_PORT=3308
MYSQL_USER=root
MYSQL_PASSWORD=your_password
MYSQL_DATABASE=db_enterprise_qa

OLLAMA_BASE_URL=http://localhost:11434
LLM_MODEL=qwen2.5:7b-instruct
EMBEDDING_MODEL=nomic-embed-text:latest
```

### 5. 启动后端服务

```bash
cd Agent_QA/server
python run.py
```

后端服务将在 http://localhost:5000 运行

### 6. 安装前端依赖

```bash
cd Agent_QA/client
npm install
```

### 7. 启动前端服务

```bash
cd Agent_QA/client
npm run dev
```

前端服务将在 http://localhost:3000 运行

## 功能特性

### 用户端功能
- 用户登录/注册
- 智能问答对话
- 历史记录查看
- 个人中心管理

### 管理员功能
- 数据统计概览
- 问答趋势图表
- 用户管理
- 文档管理
- 分类管理
- 系统日志

## 测试账号

| 用户名 | 密码 | 角色 |
|--------|------|------|
| admin | 123456 | 管理员 |
| user01 | 123456 | 普通用户 |
| user02 | 123456 | 普通用户 |
| user03 | 123456 | 普通用户 |

## API接口

### 认证接口
- POST `/api/auth/login` - 用户登录
- POST `/api/auth/register` - 用户注册
- POST `/api/auth/logout` - 用户登出
- GET `/api/auth/info` - 获取用户信息
- POST `/api/auth/change-password` - 修改密码

### 问答接口
- POST `/api/chat/query` - 发起问答
- GET `/api/chat/history` - 获取问答历史
- GET `/api/chat/sessions` - 获取会话列表
- POST `/api/chat/rating` - 评价回答

### 文档接口
- POST `/api/document/upload` - 上传文档
- GET `/api/document/list` - 获取文档列表
- GET `/api/document/<id>` - 获取文档详情
- DELETE `/api/document/<id>` - 删除文档
- GET `/api/document/categories` - 获取分类列表

### 管理员接口
- GET `/api/admin/users` - 获取用户列表
- POST `/api/admin/user` - 添加用户
- PUT `/api/admin/user/<id>` - 更新用户
- DELETE `/api/admin/user/<id>` - 删除用户
- GET `/api/admin/statistics` - 获取统计数据
- GET `/api/admin/chart/questions` - 问答趋势图表
- GET `/api/admin/chart/categories` - 分类分布图表
- GET `/api/admin/logs` - 系统日志

## 学习要点

1. **RAG架构**: 了解检索增强生成的基本原理
2. **向量数据库**: Chroma的使用和文档向量化
3. **LangChain**: 链式调用和提示模板
4. **前后端分离**: RESTful API设计
5. **JWT认证**: 无状态身份验证
6. **权限控制**: 基于角色的访问控制

## 注意事项

1. 首次运行需要确保Ollama服务已启动并下载了所需模型
2. 上传的文档会自动分块并向量化存储
3. 向量数据库存储在 `server/chroma_db` 目录
4. 生产环境请修改默认密钥和密码
