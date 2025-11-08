# 排班管理系统 (Schedule Management System)

一个基于Python Flask的排班管理系统，提供排班计划、人员管理和任务分配功能。

## 项目结构

```
Python/
├── src/                    # 源代码目录
│   └── schedule/           # 排班系统核心模块
│       ├── interfaces/     # 接口层
│       ├── application/    # 应用层
│       ├── domain/         # 领域层
│       └── infrastructure/ # 基础设施层
├── sql/                    # 数据库脚本
├── tests/                  # 测试代码
├── web/                    # 前端静态文件
├── requirements.txt        # Python依赖包
└── run_app.py             # 应用启动脚本
```

## 功能特性

- ✅ 排班计划管理
- ✅ 人员信息管理
- ✅ 任务分配功能
- ✅ RESTful API接口
- ✅ 数据库持久化
- ✅ 单元测试覆盖

## 快速开始

### 环境要求

- Python 3.8+
- MySQL 5.7+
- Flask 2.0+

### 安装依赖

```bash
pip install -r requirements.txt
```

### 数据库配置

1. 复制示例配置文件：
```bash
cp src/schedule/infrastructure/db/config.example.py src/schedule/infrastructure/db/config.py
```

2. 编辑 `src/schedule/infrastructure/db/config.py` 文件，填入实际的数据库连接信息

3. 运行数据库初始化脚本（位于 `sql/` 目录）

### 启动应用

```bash
# 方式1：使用Python脚本（推荐）
python run_app.py

# 方式2：使用Flask命令行
set FLASK_APP=src/schedule/interfaces/web/app.py
flask run --host=0.0.0.0 --port=5000
```

应用将在 http://localhost:5000 启动

### 运行测试

```bash
# 运行所有测试
pytest

# 运行特定测试模块
pytest tests/unit/
pytest tests/integration/
```

## API文档

### 排班相关接口

- `GET /api/schedule` - 获取排班列表
- `POST /api/schedule` - 创建排班计划
- `PUT /api/schedule/{id}` - 更新排班信息
- `DELETE /api/schedule/{id}` - 删除排班

### 人员管理接口

- `GET /api/staff` - 获取人员列表
- `POST /api/staff` - 添加人员
- `PUT /api/staff/{id}` - 更新人员信息

## 开发指南

### 代码结构说明

项目采用分层架构设计：

- **领域层 (domain)**: 核心业务逻辑和实体定义
- **应用层 (application)**: 用例和业务流程
- **接口层 (interfaces)**: Web API和控制器
- **基础设施层 (infrastructure)**: 数据库、外部服务等

### 添加新功能

1. 在对应层级创建模块
2. 编写单元测试
3. 更新API文档
4. 运行测试确保功能正常

## 部署说明

### 生产环境部署

1. 配置生产数据库
2. 设置环境变量
3. 使用WSGI服务器（如Gunicorn）
4. 配置反向代理（如Nginx）

### Docker部署

```bash
docker build -t schedule-app .
docker run -p 5000:5000 schedule-app
```

## 贡献指南

1. Fork 项目
2. 创建功能分支
3. 提交更改
4. 推送到分支
5. 创建Pull Request

## 许可证

本项目采用 MIT 许可证 - 查看 LICENSE 文件了解详情

## 联系方式

如有问题或建议，请通过以下方式联系：
- 项目Issues: [项目Issues页面]
- 邮箱: [联系邮箱]
