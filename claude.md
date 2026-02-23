# 项目探索报告

## 项目概述

MyAgent 是一个类似 Claude Code 的智能代理系统，支持工具调用、检索增强生成、模型上下文协议、技能系统和任务规划。

## 项目结构

```
myagent/
├── core/                # 核心模块
│   ├── agent.py         # Agent核心引擎
│   ├── config_manager.py # 配置管理
│   ├── llm_manager.py   # 大模型管理
│   ├── memory_manager.py # 记忆管理
│   ├── planning.py      # 任务规划
│   ├── human_interaction.py # 人工交互
│   └── log_manager.py   # 日志管理
├── tools/               # 工具模块
│   ├── base_tool.py     # 工具基类
│   ├── file_read_tool.py # 文件读取工具
│   ├── command_tool.py  # 命令执行工具
│   ├── tool_manager.py  # 工具管理
│   ├── bash_tool.py     # Bash命令工具
│   ├── agrep_tool.py    # 文件搜索工具
│   └── glob_tool.py     # 路径匹配工具
├── config/              # 配置文件
│   └── config.yaml      # 主配置文件
├── logs/                # 日志文件
├── planning/            # 任务规划文件
├── trash/               # 临时文件
├── vector_db/           # 向量数据库
├── cli.py               # 命令行界面
└── requirements.txt     # 项目依赖
```

## 核心功能

### 1. 工具调用
- 文件读取：支持分块读取大文件
- 命令执行：支持超时控制和安全检查
- 工具管理：统一注册和管理工具
- 文件搜索：支持agrep和glob工具

### 2. 大模型集成
- 与智谱GLM-4.6V模型集成
- 支持工具调用和响应处理
- 实现智能对话

### 3. 记忆管理
- 短期记忆：存储最近的对话内容
- 长期记忆：存储重要的对话内容
- 记忆搜索：根据关键词搜索相关记忆

### 4. 配置管理
- 使用pydantic进行配置验证
- 支持YAML配置文件
- 类型安全的配置管理

### 5. 命令行界面
- 交互式对话体验
- 支持多种命令
- 美观的输出格式

### 6. 任务规划
- 支持创建和执行任务计划
- 任务分解和子任务管理
- 计划状态跟踪

### 7. 人工交互
- 支持操作确认机制
- 交互式选项选择
- 只读操作自动确认

## 配置说明

配置文件位于 `config/config.yaml`，包含以下配置项：

- **模型配置**：API密钥、基础URL、模型名称等
- **工具配置**：启用/禁用工具、工具列表等
- **记忆配置**：短期记忆和长期记忆设置
- **人工交互配置**：确认机制设置
- **日志配置**：日志级别、格式等

## 使用方法

### 启动系统
```bash
python cli.py
```

### 基本命令
- `help`：查看帮助信息
- `exit`：退出系统
- `init`：生成项目探索文件
- `model`：切换模型
- `plan`：创建任务规划
- `execute`：执行任务规划
- `plans`：列出所有任务规划

### 工具调用示例

#### 读取文件
```json
{"toolcall": {"thought": "用户要求读取文件，需要使用file_read工具", "name": "file_read", "params": {"file_path": "path/to/file.txt"}}}
```

#### 执行命令
```json
{"toolcall": {"thought": "用户要求执行命令，需要使用command工具", "name": "command", "params": {"command": "ls -la", "timeout": 30}}}
```

## 开发指南

### 添加自定义工具
1. 创建继承自 `BaseTool` 的工具类
2. 实现 `run` 方法和 `get_info` 方法
3. 在 `ToolManager` 中注册工具

### 集成新模型
1. 修改 `LLMManager` 类，添加新模型的支持
2. 更新配置文件中的模型配置

## 故障排除

### 常见错误
1. **工具调用失败**：检查工具名称和参数是否正确
2. **模型响应超时**：检查网络连接和API密钥是否正确
3. **配置文件错误**：检查配置文件格式是否正确

### 日志查看
日志文件位于 `logs/` 目录，使用JSON格式记录详细的操作和错误信息。
