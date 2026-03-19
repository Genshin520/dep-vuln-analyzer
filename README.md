# Cross-Language Dependency & Vulnerability Analyzer

基于毕业设计要求实现的跨编程语言项目依赖与漏洞传播分析工具，面向 `Java + JavaScript + Python` 的微服务或前后端分离项目。

## 技术栈

- 后端：Flask
- 图分析：networkx
- 数据库：MySQL（开发阶段支持 SQLite 快速启动）
- 前端：HTML + JavaScript + D3.js

## 功能概览

- 解析 `pom.xml`、`package.json`、`requirements.txt`
- 构建统一的跨语言依赖图
- 基于本地漏洞库进行组件版本匹配
- 使用 BFS / DFS 分析漏洞影响路径和受影响服务
- 通过 D3.js 展示依赖图和漏洞传播链路
- 保存扫描结果、组件信息和漏洞信息到数据库

## 目录结构

```text
backend/
  app/
    analysis.py
    config.py
    graph_builder.py
    main.py
    models.py
    parsers.py
    repositories.py
    vulnerability_matcher.py
    templates/
    static/
  data/
    vulnerability_db.json
sample_project/
```

## 开发环境

- Python 3.11 或 3.12
- MySQL 8.0
- IDE 推荐：VS Code 或 PyCharm Community

## Windows 配置步骤

### 1. 创建虚拟环境

```powershell
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

### 2. 创建 MySQL 数据库

```sql
CREATE DATABASE dep_vuln_analysis DEFAULT CHARACTER SET utf8mb4;
```

### 3. 配置环境变量

PowerShell:

```powershell
$env:FLASK_APP="backend/app/main.py"
$env:FLASK_ENV="development"
$env:DATABASE_URL="mysql+pymysql://root:你的密码@127.0.0.1:3306/dep_vuln_analysis"
```

如果你暂时还没装 MySQL，可以先用开发模式：

```powershell
$env:DATABASE_URL="sqlite:///analysis.db"
```

### 4. 启动系统

```powershell
python -m backend.app.main
```

浏览器访问：

`http://127.0.0.1:5000`

## IDE 推荐配置

### VS Code

- 安装扩展：`Python`、`Pylance`
- 解释器选择：项目下的 `.venv`
- 调试配置：

```json
{
  "version": "0.2.0",
  "configurations": [
    {
      "name": "Run Flask Thesis App",
      "type": "python",
      "request": "launch",
      "module": "backend.app.main",
      "console": "integratedTerminal",
      "env": {
        "DATABASE_URL": "sqlite:///analysis.db"
      }
    }
  ]
}
```

### PyCharm

- 打开项目根目录
- 配置解释器为 `.venv`
- Run/Debug Configuration 选择 `Module name`
- Module name 设置为 `backend.app.main`
- Environment variables 中加入 `DATABASE_URL`

## 使用方式

1. 打开首页
2. 输入待分析项目根目录
3. 点击“开始分析”
4. 查看依赖图、漏洞节点、传播路径和受影响服务

## 示例项目

`sample_project/` 下提供了一个跨语言微服务示例，可直接用于演示。
