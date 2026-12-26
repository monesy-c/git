# 学途智导 RAG服务 - 完整运行教程

> 项目名称：学途智导——AI学业规划与竞赛导航助手（RAG后端）
> 技术栈：Python + FastAPI + LangChain + ChromaDB
> 最后更新：2026年10月

---

## 目录

1. [项目简介](#一项目简介)
2. [环境准备](#二环境准备)
3. [安装依赖](#三安装依赖)
4. [准备PDF文件](#四准备pdf文件)
5. [初始化知识库](#五初始化知识库)
6. [启动服务](#六启动服务)
7. [API接口测试](#七api接口测试)
8. [配置大模型（可选）](#八配置大模型可选)
9. [常见问题](#九常见问题)

---

## 一、项目简介

### 1.1 功能说明

本项目是基于 **RAG（检索增强生成）** 技术的学业规划服务后端，核心功能：

1. **读取本地PDF知识库**：自动解析 `data/pdfs/` 目录下的PDF文件（培养方案、竞赛通知、政策文件等）
2. **向量检索**：将PDF内容向量化存储到ChromaDB，支持语义搜索
3. **个性化问答**：结合用户输入的个人情况（专业、年级、绩点、目标），返回针对性的学业建议
4. **竞赛推荐**：根据专业和目标，推荐适合参加的竞赛

### 1.2 技术架构

```
用户请求 → FastAPI接口
  ↓
LangChain RAG流程：
  1. 向量检索（ChromaDB + sentence-transformers）
  2. 上下文构建（检索到的PDF片段）
  3. 大模型生成（可选，未配置时使用规则引擎）
  ↓
返回个性化回答
```

### 1.3 项目结构

```
backend_rag/
├── main.py                    # 应用入口
├── config.py                  # 配置文件
├── requirements.txt           # Python依赖
├── .gitignore                 # Git忽略文件
├── api/
│   └── routes.py              # API路由定义
├── core/
│   ├── pdf_loader.py          # PDF文档加载器
│   └── vector_store.py        # 向量存储管理
├── services/
│   ├── rag_service.py         # RAG核心服务
│   └── planning_service.py    # 学业规划与竞赛推荐
├── scripts/
│   ├── init_knowledge_base.py # 知识库初始化脚本
│   └── generate_sample_pdfs.py # 生成示例PDF
└── data/
    ├── pdfs/                  # PDF文件存放目录
    └── chroma_db/            # 向量数据库（自动生成）
```

---

## 二、环境准备

### 2.1 系统要求

| 工具 | 最低版本 | 推荐版本 | 检查命令 |
|---|---|---|---|
| Python | 3.8 | 3.10+ | `python --version` |
| pip | 21.0 | 最新版 | `pip --version` |
| 内存 | 4GB | 8GB+ | - |
| 硬盘 | 5GB | 10GB+ | - |

### 2.2 安装Python

如果未安装Python：

1. 访问 https://www.python.org/downloads/
2. 下载Python 3.10或更高版本
3. 安装时勾选"Add Python to PATH"
4. 安装完成后打开命令行验证：
   ```bash
   python --version
   ```

### 2.3 创建虚拟环境（推荐）

```bash
# 进入项目目录
cd D:\AA项目\学途智导\backend_rag

# 创建虚拟环境
python -m venv venv

# 激活虚拟环境（Windows PowerShell）
.\venv\Scripts\Activate.ps1

# 或激活虚拟环境（Windows CMD）
venv\Scripts\activate.bat

# Linux/Mac
source venv/bin/activate
```

激活后命令行前缀会显示 `(venv)`。

---

## 三、安装依赖

### 3.1 安装所有依赖

```bash
pip install -r requirements.txt
```

**说明**：
- 这会安装FastAPI、LangChain、ChromaDB、sentence-transformers等所有依赖
- 首次安装可能需要5-10分钟，取决于网络速度
- 如果速度慢，可以使用国内镜像源：
  ```bash
  pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
  ```

### 3.2 安装reportlab（可选，用于生成示例PDF）

```bash
pip install reportlab
```

---

## 四、准备PDF文件

### 4.1 准备自己的PDF

将培养方案、竞赛通知、保研政策等PDF文件放入 `data/pdfs/` 目录：

```
backend_rag/
└── data/
    └── pdfs/
        ├── 计算机专业培养方案.pdf
        ├── 程序设计竞赛通知.pdf
        ├── 保研政策实施办法.pdf
        └── ...（可以放多个）
```

**支持的文件**：
- ✅ PDF格式（.pdf）
- ✅ 中文、英文均可
- ✅ 建议每个文件大小不超过10MB

### 4.2 生成示例PDF（快速体验）

如果没有现成的PDF，可以运行示例PDF生成脚本：

```bash
python scripts/generate_sample_pdfs.py
```

这会生成3个示例PDF文件：
- 计算机专业培养方案.pdf
- 程序设计竞赛通知.pdf
- 保研政策实施办法.pdf

---

## 五、初始化知识库

### 5.1 为什么要初始化？

初始化会将PDF文件内容：
1. 提取文本
2. 分割成小片段
3. 转换为向量
4. 存储到ChromaDB

这一步是必需的，只有初始化后才能进行向量检索。

### 5.2 执行初始化

```bash
python scripts/init_knowledge_base.py
```

**首次运行说明**：
- 首次运行会自动下载Embedding模型（约200MB），需要几分钟
- 之后运行会直接使用本地缓存，很快
- 如果PDF内容更新了，需要重新运行此脚本

**成功输出示例**：
```
==================================================
学途智导 - 知识库初始化
==================================================
发现 3 个PDF文件：
  - 计算机专业培养方案.pdf
  - 程序设计竞赛通知.pdf
  - 保研政策实施办法.pdf

[1/3] 加载PDF文档...
✓ 成功加载 15 个文档片段

[2/3] 构建向量索引（首次运行需下载Embedding模型，约200MB）...
✓ 向量索引构建完成，存储于: data/chroma_db

[3/3] 验证知识库...
✓ 向量库已构建

==================================================
知识库初始化完成！
  PDF文件数: 3
  文档片段数: 15
  向量库路径: data/chroma_db
==================================================
```

---

## 六、启动服务

### 6.1 启动开发服务器

```bash
uvicorn main:app --reload --port 8001
```

**说明**：
- `--reload`：代码修改后自动重启（开发时使用）
- `--port 8001`：指定端口（可以改为其他端口）

**成功输出示例**：
```
INFO:     Uvicorn running on http://0.0.0.0:8001 (Press CTRL+C to quit)
INFO:     Application startup complete.
INFO:     向量库加载成功
INFO:     大模型已配置（或"未配置大模型API"）
```

### 6.2 另一种启动方式

```bash
python main.py
```

### 6.3 验证服务

浏览器访问API文档：

```
http://localhost:8001/docs
```

如果看到Swagger文档页面，说明服务启动成功。

---

## 七、API接口测试

### 7.1 接口1：RAG智能问答

**地址**：`POST /api/ask`

**功能**：根据用户问题和个人信息，从知识库中检索相关内容并生成回答。

**请求示例**（使用curl）：

```bash
curl -X POST "http://localhost:8001/api/ask" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "保研需要多少绩点？",
    "user_info": {
      "major": "计算机科学与技术",
      "grade": 2,
      "gpa": 3.5,
      "goal": "保研"
    }
  }'
```

**响应示例**：

```json
{
  "answer": "保研一般要求绩点达到3.0以上，专业排名前30%...",
  "sources": [
    {
      "source": "保研政策实施办法.pdf",
      "doc_type": "policy",
      "content_preview": "推免条件...专业排名在前30%以内..."
    }
  ],
  "method": "rag"
}
```

**参数说明**：

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| question | string | 是 | 用户问题 |
| user_info.name | string | 否 | 姓名 |
| user_info.major | string | 否 | 专业 |
| user_info.grade | int | 否 | 年级（1-4） |
| user_info.gpa | float | 否 | 绩点（0-4） |
| user_info.goal | string | 否 | 目标（保研/考研/就业/留学） |

### 7.2 接口2：生成学业规划

**地址**：`POST /api/plan`

**功能**：根据用户专业、年级、目标，生成学业路线和竞赛推荐。

**请求示例**：

```bash
curl -X POST "http://localhost:8001/api/plan" \
  -H "Content-Type: application/json" \
  -d '{
    "user_info": {
      "name": "张同学",
      "major": "计算机科学与技术",
      "grade": 2,
      "gpa": 3.5,
      "goal": "保研"
    }
  }'
```

**响应示例**：

```json
{
  "major": "计算机科学与技术",
  "grade": 2,
  "current_stage": "大二阶段：深入学习专业核心课程，确定1-2个竞赛方向...",
  "focus_courses": ["数据结构", "操作系统", "计算机网络", "数据库系统"],
  "skill_directions": ["算法与数据结构", "系统开发", "人工智能"],
  "major_advice": "计算机专业重在实践...",
  "goal_advice": "保研看重绩点排名和综合表现...",
  "next_steps": [
    "确定1-2个竞赛方向并开始备赛",
    "参加与专业相关的实践活动或项目",
    "关注本校保研政策和名额"
  ],
  "competitions": [
    {
      "id": 1,
      "name": "全国大学生程序设计竞赛（CCPC）",
      "match_score": 85,
      "match_reason": "与计算机科学与技术专业高度相关；高含金量竞赛，有利于保研"
    }
  ]
}
```

### 7.3 使用浏览器测试

1. 打开 http://localhost:8001/docs
2. 找到 `/api/ask`，点击展开
3. 点击"Try it out"
4. 填写请求参数，点击"Execute"
5. 查看响应结果

---

## 八、配置大模型（可选）

### 8.1 为什么要配置大模型？

- **未配置**：使用本地规则引擎，回答质量一般，但能工作
- **配置后**：使用真实大模型（GPT、通义千问、智谱GLM等），回答质量显著提升

### 8.2 配置方法

创建 `.env` 文件：

```bash
# Windows PowerShell
Set-Content .env "OPENAI_API_BASE=https://your-api-endpoint/v1"
Add-Content .env "OPENAI_API_KEY=your-api-key"
Add-Content .env "OPENAI_MODEL=gpt-3.5-turbo"
```

或手动创建 `.env` 文件，内容如下：

```env
OPENAI_API_BASE=https://api.openai.com/v1
OPENAI_API_KEY=sk-your-key-here
OPENAI_MODEL=gpt-3.5-turbo
```

### 8.3 推荐使用的大模型服务

| 服务 | API地址 | 模型名称 | 特点 |
|---|---|---|---|
| OpenAI | `https://api.openai.com/v1` | `gpt-3.5-turbo` | 质量好，需翻墙 |
| 通义千问 | `https://dashscope.aliyuncs.com/compatible-mode/v1` | `qwen-plus` | 国内可用，便宜 |
| 智谱GLM | `https://open.bigmodel.cn/api/paas/v4` | `glm-4` | 国产模型，质量好 |
| DeepSeek | `https://api.deepseek.com/v1` | `deepseek-chat` | 性价比高 |

### 8.4 获取API Key

以通义千问为例：

1. 访问 https://dashscope.console.aliyun.com/
2. 注册账号并登录
3. 创建API Key
4. 复制API Key用于配置

---

## 九、常见问题

### Q1: `pip install` 安装失败

**原因**：网络问题或权限不足

**解决**：
1. 使用国内镜像源：
   ```bash
   pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
   ```
2. 清理缓存：
   ```bash
   pip cache clean
   ```
3. 加权限：
   ```bash
   pip install --user -r requirements.txt
   ```

### Q2: 初始化时下载Embedding模型失败

**原因**：网络问题

**解决**：
1. 配置代理：
   ```bash
   set HTTP_PROXY=http://your-proxy:port
   set HTTPS_PROXY=http://your-proxy:port
   ```
2. 手动下载模型并放入缓存目录

### Q3: PDF加载后文档片段数很少

**原因**：PDF可能是扫描件（图片形式），没有文本层

**解决**：
- 需要使用OCR技术识别图片中的文字（超出本教程范围）
- 或者找有文本层的PDF文件

### Q4: API返回的回答和知识库内容无关

**原因**：
1. 知识库内容太少或相关性不强
2. 用户问题过于宽泛

**解决**：
1. 增加更多相关的PDF文件
2. 让问题更具体（例如"保研需要多少绩点"而不是"怎么保研"）

### Q5: 向量库太大，占用太多空间

**原因**：PDF文件多或内容长

**解决**：
1. 减少 `CHUNK_SIZE`（在config.py中改为300）
2. 清理不需要的PDF文件后重新初始化
3. 定期清理 `data/chroma_db/` 目录

### Q6: 端口被占用

**原因**：8001端口已被其他程序占用

**解决**：
1. 换一个端口启动：
   ```bash
   uvicorn main:app --reload --port 8002
   ```
2. 或查找并关闭占用端口的程序

### Q7: 如何更新知识库？

当PDF文件有更新时：

1. 更新 `data/pdfs/` 目录下的PDF文件
2. 重新运行初始化脚本：
   ```bash
   python scripts/init_knowledge_base.py
   ```
3. 重新启动服务（如果服务正在运行）

### Q8: 没有大模型API Key能使用吗？

可以。系统会自动降级到本地规则引擎，基本功能不受影响，只是回答质量会降低。

---

## 十、进阶使用

### 10.1 自定义知识库路径

修改 `config.py`：

```python
PDF_DIR = "your/custom/pdf/path"
CHROMA_PATH = "your/custom/chroma/path"
```

### 10.2 调整检索参数

修改 `config.py`：

```python
TOP_K = 6        # 增加检索数量
CHUNK_SIZE = 300  # 减小文本块大小
```

### 10.3 使用不同Embedding模型

修改 `config.py`：

```python
# 更强大的中文模型（更大，效果更好）
EMBEDDING_MODEL = "BAAI/bge-large-zh-v1.5"

# 更轻量的模型（更小，速度快）
EMBEDDING_MODEL = "sentence-transformers/paraphrase-xlm-r-multilingual-v1"
```

---

## 十一、总结

### 快速启动清单

```bash
# 1. 进入项目目录
cd D:\AA项目\学途智导\backend_rag

# 2. 创建虚拟环境
python -m venv venv
.\venv\Scripts\Activate.ps1

# 3. 安装依赖
pip install -r requirements.txt

# 4. 生成示例PDF（可选）
python scripts/generate_sample_pdfs.py

# 5. 初始化知识库
python scripts/init_knowledge_base.py

# 6. 启动服务
uvicorn main:app --reload --port 8001

# 7. 访问API文档
# 浏览器打开: http://localhost:8001/docs
```

恭喜！你已经成功部署了学途智导RAG服务。🎉
