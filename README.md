# MyAgent 智能代理系统

MyAgent 是一个类似 Claude Code 的智能代理系统，支持工具调用、检索增强生成、模型上下文协议、技能系统和任务规划。

## 核心功能

- **工具调用**：支持文件操作、命令执行、搜索等工具
- **检索增强生成**：向量数据库搜索和AST文件搜索
- **模型上下文协议**：参考Claude Code的MCP实现
- **技能系统**：自定义技能扩展
- **任务规划**：自动生成执行计划
- **记忆管理**：长期记忆和短期记忆
- **人工交互**：用户确认机制和Always选项
- **命令行界面**：交互式对话
- **日志系统**：JSON格式的详细日志
- **配置管理**：YAML配置文件和环境变量覆盖
- **错误处理**：超时控制、重试机制、降级策略

## 项目结构

```
myagent/
├── core/                # 核心模块
│   ├── agent.py         # Agent核心引擎
│   ├── config_manager.py # 配置管理
│   ├── llm_manager.py   # 大模型管理
│   └── memory_manager.py # 记忆管理（待实现）
├── tools/               # 工具模块
│   ├── base_tool.py     # 工具基类
│   ├── file_read_tool.py # 文件读取工具
│   ├── command_tool.py  # 命令执行工具
│   └── tool_manager.py  # 工具管理
├── config/              # 配置文件
│   └── config.yaml      # 主配置文件
├── logs/                # 日志文件
├── planning/            # 任务规划文件
├── trash/               # 临时文件
├── vector_db/           # 向量数据库
├── cli.py               # 命令行界面
└── requirements.txt     # 项目依赖
```

## 安装说明

1. **克隆项目**：
   ```bash
   git clone <repository-url>
   cd myagent
   ```

2. **安装依赖**：
   ```bash
   pip install -r requirements.txt
   ```

3. **配置环境**：
   - 编辑 `config/config.yaml` 文件，设置API密钥等配置项

## 使用方法

### 命令行界面

```bash
python cli.py
```

然后输入以下命令测试功能：
- `help` - 查看帮助信息
- `读取文件` - 测试文件读取工具
- `执行命令` - 测试命令执行工具
- `exit` - 退出系统

### 工具调用示例

#### 读取文件
```json
{"toolcall": {"thought": "用户要求读取文件，需要使用file_read工具", "name": "file_read", "params": {"file_path": "path/to/file.txt"}}}
```

#### 执行命令
```json
{"toolcall": {"thought": "用户要求执行命令，需要使用command工具", "name": "command", "params": {"command": "ls -la", "timeout": 30}}}
```

## 配置说明

配置文件位于 `config/config.yaml`，包含以下配置项：

- **模型配置**：API密钥、基础URL、模型名称、超时设置等
- **工具配置**：启用/禁用工具、工具列表等
- **记忆配置**：短期记忆和长期记忆设置
- **人工交互配置**：确认机制设置
- **日志配置**：日志级别、格式等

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

## 许可证

[MIT License](LICENSE)
