# MyAgent 项目需求文档 (PRD)

## 1. 项目概述

MyAgent 是一个类似 Claude Code 的智能代理系统，支持工具调用（Tool Calling）、检索增强生成（RAG）、模型上下文协议（MCP）、技能扩展（Skills）和任务规划（Planning）。系统通过命令行交互，并提供后台监控页面用于查看运行日志。

系统具备智能的任务规划能力，能够自动判断任务复杂度，简单询问直接提供答案，复杂项目自动生成执行计划并请求用户确认。规划文件以 `planning-` 前缀存储，支持用户手动编辑和Agent重新加载执行。

## 2. 功能需求

### 2.1 核心功能

#### 2.1.1 工具调用（Tool Calling）
- 支持常见工具：
  - `glob`: 文件模式匹配
  - `bash`: 命令行执行
  - `agrep`: 文本搜索
  - `web_search`: 网络搜索工具
  - `file_read`: 文件读取（只读，无需确认）
  - `file_write`: 文件写入（需要确认）
  - `file_edit`: 文件编辑（需要确认）
  - `file_delete`: 文件删除（需要确认）
- 支持自定义工具扩展

#### 2.1.1.1 文件操作工具
- **文件读取（file_read）**：
  - 支持读取文件内容
  - 支持读取指定行范围
  - 支持二进制文件读取
  - 只读操作，无需用户确认
  - 自动处理大文件（分块读取）
- **文件写入（file_write）**：
  - 支持创建新文件
  - 支持覆盖现有文件
  - 支持追加内容到文件
  - 写入操作需要用户确认
  - 提供文件预览功能
- **文件编辑（file_edit）**：
  - 支持基于搜索替换的编辑
  - 支持行号范围的编辑
  - 支持正则表达式替换
  - 编辑操作需要用户确认
  - 显示修改前后的对比
- **文件删除（file_delete）**：
  - 支持删除文件
  - 支持删除目录（递归删除）
  - 删除操作需要用户确认
  - 提供文件/目录预览
  - 支持回收站机制（可选）

#### 2.1.1.2 网络搜索（Web Search）
- 支持多种搜索引擎（Google、Bing、DuckDuckGo、Baidu等）
- 支持搜索结果的结构化提取
- 支持搜索结果的缓存
- 支持搜索结果的摘要和过滤
- 支持自定义搜索参数（时间范围、语言、地区等）

#### 2.1.2 RAG（检索增强生成）
- RAG 功能以 Tool 的方式提供给 Agent
- 支持知识库管理

##### 2.1.2.1 向量数据库搜索
- 支持多种向量数据库（Chroma、FAISS、Qdrant）
- 支持文本的向量化存储
- 支持语义搜索和相似度检索
- 支持向量索引的增量更新
- 支持向量数据库的配置（维度、距离度量等）

##### 2.1.2.2 AST 文件搜索
- 支持代码文件的 AST（抽象语法树）解析
- 支持基于 AST 结构的代码搜索
- 支持函数、类、变量的语义搜索
- 支持跨文件的代码依赖分析
- 支持多种编程语言的 AST 解析（Python、JavaScript、TypeScript、Go、Java等）
- 支持代码片段的精确匹配和模糊匹配

#### 2.1.3 MCP（Model Context Protocol）
- 支持 MCP 协议
- 参考 Claude Code 的 MCP 创建方式
- 支持动态加载 MCP 服务器

#### 2.1.4 Skills（技能系统）
- 支持自定义技能扩展
- 参考 Claude Code 的 Skill 创建方式
- 支持技能的动态加载和管理

#### 2.1.5 子代理（Sub Agent）
- 支持创建和管理子代理
- 子代理运行日志存储格式：`subagent-<subagent-name>-<timestamp>.json`
- 支持子代理的独立上下文管理

#### 2.1.6 Todo List（任务列表）
- 支持创建和管理任务列表
- 任务列表以文件形式存储（`todo.json`）
- 支持任务的增删改查
- 支持任务状态管理（pending、in_progress、completed）
- 支持任务优先级设置（high、medium、low）
- 支持任务依赖关系
- 支持任务的超时和提醒
- 支持任务的批量操作
- 任务列表实时更新到文件
- 支持任务历史记录

#### 2.1.7 人工交互（Human Interaction）
- 支持大模型在不确定时向用户提问
- 支持用户在执行过程中提供输入
- 支持确认机制（如执行危险操作前确认）
- 支持多选项选择（用户从多个选项中选择）
- 支持自由文本输入
- 交互记录保存到日志
- 支持超时自动处理（用户长时间未响应）
- 支持交互的跳过和默认值

##### 2.1.7.1 确认策略
- **无需确认的操作**：
  - 文件读取（file_read）
  - 文件搜索（glob、agrep）
  - 网络搜索（web_search）
  - 查询类操作
- **需要确认的操作**：
  - 文件写入（file_write）
  - 文件编辑（file_edit）
  - 文件删除
  - 运行外部程序（bash）
  - 系统配置修改
  - 危险操作（如格式化磁盘、删除重要文件等）

##### 2.1.7.2 确认选项
- **单次确认**：
  - 仅对当前操作进行确认
  - 确认后执行，拒绝后跳过
- **Always 选项**：
  - 提供"Always"选项，避免重复确认
  - 选择"Always"后，同类操作自动执行，无需再次确认
  - "Always"设置可配置持久化（保存到配置文件）
  - 支持按操作类型分别设置"Always"
  - 支持重置"Always"设置
- **Always 选项示例**：
  ```
  是否允许写入文件 /path/to/file?
  [1] Yes (仅此一次)
  [2] No (拒绝)
  [3] Always (总是允许文件写入)
  [4] Always for this file (总是允许此文件)
  ```

##### 2.1.7.3 确认级别
- **安全级别**：
  - 只读操作：无需确认
  - 低风险操作（如写入非关键文件）：可配置确认
  - 中风险操作（如运行程序）：需要确认
  - 高风险操作（如删除文件、修改配置）：强制确认，不提供"Always"选项
- **可配置性**：
  - 用户可自定义确认级别
  - 支持按文件路径、操作类型设置确认规则
  - 支持白名单和黑名单机制

#### 2.1.8 Planning（任务规划）
- 支持复杂任务的自动规划
- 简单询问直接提供答案，无需规划
- 复杂项目自动生成执行计划
- 规划内容需要用户确认后执行
- 规划文件以 `planning-` 前缀存储
- 支持用户手动编辑规划文件
- Agent 重新加载规划文件后执行

##### 2.1.8.1 规划触发条件
- **简单询问（无需规划）**：
  - 单一问题的回答
  - 简单的信息查询
  - 代码片段的解释
  - 快速命令执行
  - 文件内容查看
- **复杂项目（需要规划）**：
  - 多步骤任务
  - 涉及多个文件的操作
  - 需要创建新功能或模块
  - 重构或大规模修改
  - 需要多次迭代的任务
  - 跨多个工具的复杂操作

##### 2.1.8.2 规划生成
- **规划内容**：
  - 任务概述和目标
  - 执行步骤列表（按顺序）
  - 每个步骤的详细说明
  - 每个步骤使用的工具
  - 预期的输出结果
  - 潜在的风险和注意事项
- **规划格式**：
  - 结构化的文本格式
  - 支持层级结构（阶段、步骤、子步骤）
  - 支持条件分支
  - 支持循环和迭代
  - 支持依赖关系标注

##### 2.1.8.3 规划文件管理
- **文件命名**：
  - 格式：`planning-<task-name>-<timestamp>.md`
  - 示例：`planning-add-auth-feature-20240101-120000.md`
- **存储位置**：
  - Agent 运行目录下的 `planning/` 子目录
  - 可配置存储路径
- **文件格式**：
  - Markdown 格式
  - 包含元数据（任务名称、创建时间、状态等）
  - 包含规划内容
  - 包含执行日志（执行后更新）

##### 2.1.8.4 规划确认与执行
- **规划确认流程**：
  1. Agent 生成规划并保存到文件
  2. 显示规划摘要给用户
  3. 询问用户是否确认规划
  4. 用户可选择：
     - 确认并执行
     - 修改规划后执行
     - 取消规划
- **规划修改**：
  - 用户可手动编辑规划文件
  - Agent 检测到规划文件修改后重新加载
  - 支持规划文件的版本对比
  - 支持规划文件的导入导出
- **规划执行**：
  - 按照规划文件的步骤顺序执行
  - 每个步骤执行前确认（可配置）
  - 执行过程中记录日志
  - 执行完成后更新规划文件状态
  - 支持从指定步骤继续执行
  - 支持跳过某些步骤
  - 支持回退到之前的步骤

##### 2.1.8.5 规划状态管理
- **规划状态**：
  - `draft`: 草稿状态，待确认
  - `confirmed`: 已确认，待执行
  - `in_progress`: 执行中
  - `completed`: 已完成
  - `failed`: 执行失败
  - `cancelled`: 已取消
- **状态更新**：
  - 实时更新规划文件中的状态
  - 记录每个步骤的执行状态
  - 记录执行时间和结果
  - 记录错误和异常信息

##### 2.1.8.6 规划与 Todo List 集成
- 规划确认后自动创建对应的 Todo List
- 规划步骤映射到 Todo List 任务
- 规划执行时同步更新 Todo List 状态
- 支持从 Todo List 查看规划进度
- 支持从规划跳转到对应的 Todo List 任务

### 2.2 日志系统

#### 2.2.1 日志内容
- 用户输入记录
- Agent 运行过程
- 最终输出结果
- 与大模型的交互记录（包含请求和响应的完整内容）

#### 2.2.2 日志格式
- 存储格式：JSON
- 每个日志项包含：
  - 时间戳（timestamp）
  - 用户输入（user_input）
  - Agent 运行过程（agent_process）
    - 每个 Tool 的调用记录
    - 每个 Tool 的输入和输出
  - 最终输出（final_output）

#### 2.2.3 日志存储
- 主 Agent 日志：存储在运行目录下
- Sub Agent 日志：`subagent-<subagent-name>-<timestamp>.json`

### 2.3 记忆管理

#### 2.3.1 记忆类型
- **长期记忆**（Long Memory）
  - 存储路径：Agent 工作目录下的 `longmemory.json`
  - 用途：存储跨会话的持久化信息
- **短期记忆**（Short Memory）
  - 存储路径：Agent 运行目录下的 `shortmemory.json`
  - 用途：存储当前会话的临时信息

#### 2.3.2 记忆管理
- 用户可手动编辑记忆文件来调整记忆内容
- 支持记忆的增删改查
- 记忆内容影响 Agent 的上下文窗口

### 2.4 交互界面

#### 2.4.1 命令行界面（CLI）
- 类似 Claude Code 的交互方式
- 支持命令行参数配置
- 支持交互式对话模式
- 支持命令历史记录和快速重放
- 支持命令和参数的自动补全
- 内置帮助系统和命令提示
- 支持中断正在执行的任务（Ctrl+C）
- **模型切换**：
  - 支持通过命令行参数指定模型
  - 支持在运行时切换模型
  - 显示当前使用的模型信息
  - 支持查看可用模型列表

#### 2.4.2 后台监控页面
- 查看 Agent 和大模型交互信息
- 显示用户输入、运行过程和最终输出
- 实时更新运行状态
- 支持历史日志查询
- 支持日志的统计和分析功能

### 2.5 流式输出与交互优化

#### 2.5.1 流式响应
- 支持大模型的流式输出（Streaming）
- 实时显示生成内容，提升用户体验
- 支持流式输出的暂停和恢复

#### 2.5.2 进度显示
- 长时间任务的进度提示
- 显示当前执行的工具和状态
- 估计剩余时间

#### 2.5.3 输出格式
- 支持 Markdown 格式渲染
- 代码语法高亮
- 支持表格、列表等富文本格式

### 2.6 配置管理

#### 2.6.1 配置文件
- 统一的配置文件（`config.yaml` 或 `.env`）
- 支持模型配置（API密钥、端点、模型名称等）
  - **默认模型配置**：
    - Provider: zhipu（智谱）
    - Model: glm-4.6v
    - API Endpoint: https://open.bigmodel.cn/api/paas/v4
    - 用途：开发测试
  - 支持切换到其他模型（DeepSeek、QWEN、Ollama等）
- 支持工具配置（超时时间、重试次数等）
- 支持日志配置（日志级别、存储路径等）

#### 2.6.2 环境变量
- 支持通过环境变量覆盖配置
- 敏感信息（如API密钥）优先从环境变量读取
- 支持多环境配置（开发/测试/生产）

#### 2.6.3 配置验证
- 启动时验证配置的有效性
- 配置错误时给出明确的错误提示
- 提供配置示例和默认值

### 2.7 错误处理与容错

#### 2.7.1 超时控制
- **大模型请求超时**：
  - 默认超时时间：60秒（可配置）
  - 超时后自动取消请求
  - 给出明确错误提示："大模型响应超时，请检查网络连接或稍后重试"
  - 记录超时事件到日志
- **工具调用超时**：
  - 每个工具可配置独立的超时时间
  - bash 工具默认超时：30秒
  - 超时后终止工具执行
  - 给出明确错误提示："工具执行超时，已自动终止"

#### 2.7.2 重试机制
- **API调用重试**：
  - 网络错误时自动重试（默认3次，可配置）
  - 指数退避策略（1s, 2s, 4s）
  - 仅对可重试错误进行重试（网络错误、5xx错误）
  - 4xx错误不重试，直接返回错误
- **工具调用重试**：
  - 部分工具支持重试（如网络请求类工具）
  - bash 工具不重试

#### 2.7.3 错误恢复
- **大模型无响应处理**：
  - 检测连接断开或无响应
  - 自动尝试重新连接
  - 多次失败后进入降级模式
  - 给出明确提示："大模型连接失败，已进入降级模式，部分功能可能受限"
- **任务中断恢复**：
  - 支持从断点恢复执行
  - 记录任务执行状态
  - 用户可选择继续或放弃

#### 2.7.4 降级策略
- 大模型不可用时，提供基础功能
- 工具不可用时，跳过该工具继续执行
- RAG 不可用时，仅使用大模型能力
- 降级状态在监控页面明确显示

#### 2.7.5 错误提示
- 所有错误都有明确的错误信息
- 错误信息包含：
  - 错误类型
  - 错误原因
  - 建议的解决方案
- 错误日志包含完整的堆栈信息
- 用户友好的错误提示（避免技术术语）

#### 2.7.6 卡死检测与处理
- **心跳检测**：
  - 定期检测大模型连接状态
  - 超过阈值未响应则判定为卡死
- **强制终止**：
  - 检测到卡死后，给出明确提示："检测到系统卡死，是否强制终止？"
  - 支持用户手动强制终止（Ctrl+C）
  - 强制终止后清理资源，记录状态
- **状态恢复**：
  - 卡死后提供恢复选项
  - 显示卡死时的执行状态
  - 允许用户选择重试或跳过

### 2.8 监控与告警

#### 2.8.1 性能指标
- 响应时间统计（平均、最大、最小）
- 成功率统计
- Token 使用量统计
- 内存和 CPU 占用
- 工具调用次数和成功率

#### 2.8.2 健康检查
- 系统健康状态监控
- 大模型连接状态检查
- 工具可用性检查
- 磁盘空间检查

#### 2.8.3 告警机制
- 异常情况的告警通知
- 告警级别：信息、警告、错误、严重
- 告警方式：日志记录、控制台输出
- 告警规则可配置

### 2.9 数据管理

#### 2.9.1 数据备份
- 日志和记忆数据的定期备份
- 支持手动触发备份
- 备份文件命名：`backup-<timestamp>.tar.gz`

#### 2.9.2 数据清理
- 过期日志的自动清理（可配置保留天数）
- 临时文件的自动清理
- 提供清理命令和工具

#### 2.9.3 数据导入导出
- 支持记忆数据的批量导入导出
- 支持日志数据的导出
- 支持配置数据的导出

### 2.10 开发与测试支持

#### 2.10.1 调试模式
- 详细的调试日志
- 支持日志级别配置（DEBUG, INFO, WARNING, ERROR）
- 显示详细的执行流程

#### 2.10.2 测试工具
- 内置测试框架
- 提供测试用例示例
- 支持单元测试和集成测试

#### 2.10.3 Mock工具
- 模拟大模型响应的测试工具
- 支持预设的响应模板
- 支持录制和回放

### 2.11 成本控制

#### 2.11.1 Token统计
- 大模型 Token 消耗统计
- 按会话、按工具统计
- 实时显示 Token 使用量

#### 2.11.2 成本预估
- 根据 Token 使用量预估成本
- 支持不同模型的费率配置
- 显示预估费用

#### 2.11.3 缓存优化
- 相同请求的缓存机制
- 减少重复请求的 Token 消耗
- 缓存可配置和清理

## 3. 架构需求

### 3.1 技术栈约束
- **禁止使用**：LangChain 等第三方框架
- **允许使用**：
  - Python 标准库
  - `requests`: HTTP 请求
  - `pydantic`: 数据验证
  - `openai`: OpenAI API 客户端

### 3.2 系统架构
- 模块化设计，易于扩展
- 插件式工具加载机制
- 清晰的层次结构（表示层、业务层、数据层）

## 4. 性能需求

### 4.1 模型支持
- 支持 OpenAI 标准接口
- 支持的模型：
  - DeepSeek
  - GLM（智谱）
    - 默认模型：GLM-4.6V（用于开发测试）
  - QWEN（通义千问）
  - 本地模型（Mac 上的 Ollama）
- 模型配置支持：
  - API 端点配置
  - 模型名称配置
  - API 密钥配置
  - 超时和重试配置

### 4.2 并发控制
- 云端模型：支持并发请求
- 本地模型：仅支持串行请求

### 4.3 性能指标
- 响应时间：< 2s（首次响应）
- 日志写入延迟：< 100ms
- 内存占用：< 500MB（空闲状态）

## 5. 数据模型

### 5.1 日志数据结构
```json
{
  "timestamp": "2024-01-01T00:00:00Z",
  "user_input": "用户输入内容",
  "agent_process": {
    "tool_calls": [
      {
        "tool_name": "glob",
        "input": {"pattern": "*.py"},
        "output": ["file1.py", "file2.py"]
      }
    ],
    "llm_interactions": [
      {
        "request": "请求内容",
        "response": "响应内容",
        "model": "gpt-4"
      }
    ]
  },
  "final_output": "最终输出结果"
}
```

### 5.2 记忆数据结构
```json
{
  "type": "long|short",
  "entries": [
    {
      "key": "记忆键",
      "value": "记忆值",
      "timestamp": "2024-01-01T00:00:00Z"
    }
  ]
}
```

### 5.3 配置数据结构
```json
{
  "model": {
    "provider": "zhipu",
    "api_key": "sk-xxx",
    "base_url": "https://open.bigmodel.cn/api/paas/v4",
    "model_name": "glm-4.6v",
    "timeout": 60,
    "max_retries": 3
  },
  "tools": {
    "bash": {
      "enabled": true,
      "timeout": 30,
      "allowed_commands": ["ls", "cat", "grep"],
      "require_confirmation": true,
      "allow_always": true
    },
    "glob": {
      "enabled": true,
      "max_results": 1000,
      "require_confirmation": false
    },
    "agrep": {
      "enabled": true,
      "require_confirmation": false,
      "max_results": 1000,
      "case_sensitive": false
    },
    "file_read": {
      "enabled": true,
      "require_confirmation": false,
      "max_file_size_mb": 100,
      "chunk_size": 8192
    },
    "file_write": {
      "enabled": true,
      "require_confirmation": true,
      "allow_always": true,
      "show_preview": true
    },
    "file_edit": {
      "enabled": true,
      "require_confirmation": true,
      "allow_always": true,
      "show_diff": true
    },
    "file_delete": {
      "enabled": true,
      "require_confirmation": true,
      "allow_always": false,
      "use_trash": true,
      "trash_dir": "./trash"
    },
    "web_search": {
      "enabled": true,
      "engine": "google|bing|duckduckgo|baidu",
      "api_key": "search-api-key",
      "max_results": 10,
      "cache_enabled": true,
      "cache_ttl": 3600,
      "require_confirmation": false
    },
    "rag": {
      "enabled": true,
      "vector_db": {
        "type": "chroma",
        "path": "./vector_db",
        "collection": "documents",
        "dimension": 1536,
        "distance_metric": "cosine"
      },
      "ast_search": {
        "enabled": true,
        "languages": ["python", "javascript", "typescript", "go", "java"],
        "cache_enabled": true
      }
    },
    "todo_list": {
      "enabled": true,
      "file_path": "./todo.json",
      "auto_save": true,
      "auto_load": true
    },
    "human_interaction": {
      "enabled": true,
      "default_timeout": 60,
      "auto_confirm_safe_operations": false,
      "log_interactions": true,
      "confirmation_policy": {
        "read_only_operations": "never",
        "low_risk_operations": "ask",
        "medium_risk_operations": "ask",
        "high_risk_operations": "force_ask"
      },
      "always_settings": {
        "file_write": false,
        "file_edit": false,
        "bash": false,
        "per_file_rules": {}
      }
    },
    "planning": {
      "enabled": true,
      "auto_planning": true,
      "planning_dir": "./planning",
      "file_prefix": "planning-",
      "file_format": "json",
      "require_confirmation": true,
      "auto_create_todo": true,
      "simple_task_threshold": {
        "max_steps": 3,
        "max_files": 2,
        "max_tools": 2
      },
      "execution": {
        "step_confirmation": "ask",
        "allow_skip_steps": true,
        "allow_retry_steps": true,
        "auto_save_progress": true
      }
    }
  },
  "logging": {
    "level": "INFO",
    "log_dir": "./logs",
    "retention_days": 30
  },
  "memory": {
    "long_memory_path": "./longmemory.json",
    "short_memory_path": "./shortmemory.json"
  }
}
```

### 5.4 错误日志数据结构
```json
{
  "timestamp": "2024-01-01T00:00:00Z",
  "error_type": "TimeoutError",
  "error_message": "大模型响应超时",
  "error_code": "TIMEOUT",
  "stack_trace": "完整堆栈信息",
  "context": {
    "model": "gpt-4",
    "request_id": "req-123",
    "timeout": 60
  },
  "suggestion": "请检查网络连接或稍后重试"
}
```

### 5.5 性能指标数据结构
```json
{
  "timestamp": "2024-01-01T00:00:00Z",
  "metrics": {
    "response_time": {
      "avg": 1.5,
      "max": 5.2,
      "min": 0.8
    },
    "success_rate": 0.98,
    "token_usage": {
      "total": 10000,
      "prompt": 8000,
      "completion": 2000
    },
    "resource_usage": {
      "memory_mb": 256,
      "cpu_percent": 15.5
    },
    "tool_calls": {
      "total": 50,
      "success": 48,
      "failed": 2
    }
  }
}
```

### 5.6 Todo List 数据结构
```json
{
  "version": "1.0",
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T01:00:00Z",
  "tasks": [
    {
      "id": "task-001",
      "title": "任务标题",
      "description": "任务详细描述",
      "status": "pending|in_progress|completed",
      "priority": "high|medium|low",
      "created_at": "2024-01-01T00:00:00Z",
      "updated_at": "2024-01-01T00:30:00Z",
      "completed_at": null,
      "depends_on": ["task-002"],
      "timeout": 3600,
      "metadata": {
        "tags": ["bugfix", "urgent"],
        "assignee": "agent"
      }
    }
  ],
  "statistics": {
    "total": 10,
    "pending": 5,
    "in_progress": 3,
    "completed": 2
  }
}
```

### 5.7 Planning 数据结构
```json
{
  "planning_id": "planning-001",
  "task_name": "添加认证功能",
  "version": "1.0",
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T01:00:00Z",
  "status": "draft|confirmed|in_progress|completed|failed|cancelled",
  "metadata": {
    "user_input": "用户原始输入",
    "estimated_duration": 3600,
    "estimated_cost": 0.5,
    "tags": ["feature", "auth"]
  },
  "overview": {
    "goal": "实现用户认证功能",
    "description": "添加登录、注册、权限管理等认证相关功能",
    "scope": ["backend", "frontend"],
    "risks": ["需要修改数据库结构", "可能影响现有用户"]
  },
  "steps": [
    {
      "id": "step-001",
      "title": "设计认证方案",
      "description": "选择合适的认证方案和技术栈",
      "order": 1,
      "status": "pending|in_progress|completed|skipped|failed",
      "tools": ["web_search", "file_read"],
      "dependencies": [],
      "estimated_time": 300,
      "substeps": [
        {
          "id": "substep-001",
          "title": "调研现有认证方案",
          "description": "调研JWT、OAuth2等认证方案",
          "status": "pending"
        }
      ],
      "execution": {
        "started_at": null,
        "completed_at": null,
        "output": "执行结果",
        "error": null
      }
    }
  ],
  "execution_log": [
    {
      "timestamp": "2024-01-01T00:30:00Z",
      "event": "step_started",
      "step_id": "step-001",
      "message": "开始执行步骤：设计认证方案"
    }
  ],
  "todo_list_mapping": {
    "planning_id": "planning-001",
    "todo_file": "./todo.json",
    "task_mappings": [
      {
        "step_id": "step-001",
        "task_id": "task-001"
      }
    ]
  }
}
```

### 5.8 人工交互数据结构
```json
{
  "interaction_id": "interaction-001",
  "timestamp": "2024-01-01T00:00:00Z",
  "type": "question|confirmation|choice|input",
  "question": "请确认是否执行此操作？",
  "options": [
    {
      "label": "确认",
      "value": "confirm",
      "description": "继续执行操作"
    },
    {
      "label": "取消",
      "value": "cancel",
      "description": "取消操作"
    }
  ],
  "default_value": "confirm",
  "timeout": 60,
  "user_response": {
    "value": "confirm",
    "responded_at": "2024-01-01T00:00:05Z"
  },
  "context": {
    "task_id": "task-001",
    "operation": "file_delete",
    "file_path": "/path/to/file"
  }
}
```

### 5.9 文件操作数据结构
```json
{
  "operation_id": "file-op-001",
  "timestamp": "2024-01-01T00:00:00Z",
  "operation_type": "read|write|edit|delete",
  "file_path": "/path/to/file",
  "operation_details": {
    "read": {
      "line_range": [1, 100],
      "encoding": "utf-8",
      "chunk_size": 8192
    },
    "write": {
      "content": "文件内容",
      "mode": "overwrite|append",
      "encoding": "utf-8"
    },
    "edit": {
      "search_pattern": "搜索内容",
      "replace_pattern": "替换内容",
      "use_regex": false,
      "line_range": [10, 20]
    }
  },
  "confirmation": {
    "required": true,
    "always_allowed": false,
    "user_choice": "yes|no|always|always_for_file",
    "responded_at": "2024-01-01T00:00:05Z"
  },
  "result": {
    "success": true,
    "bytes_processed": 1024,
    "lines_processed": 50,
    "preview": "操作预览内容（前100字符）"
  }
}
```

### 5.10 网络搜索数据结构
```json
{
  "search_id": "search-001",
  "timestamp": "2024-01-01T00:00:00Z",
  "query": "搜索关键词",
  "engine": "google|bing|duckduckgo",
  "parameters": {
    "language": "zh-CN",
    "region": "CN",
    "time_range": "week",
    "max_results": 10
  },
  "results": [
    {
      "title": "搜索结果标题",
      "url": "https://example.com",
      "snippet": "搜索结果摘要",
      "published_date": "2024-01-01",
      "relevance_score": 0.95
    }
  ],
  "summary": "搜索结果摘要",
  "cached": false
}
```

### 5.11 向量数据库搜索数据结构
```json
{
  "search_id": "vector-search-001",
  "timestamp": "2024-01-01T00:00:00Z",
  "query": "搜索文本",
  "query_vector": [0.1, 0.2, 0.3],
  "vector_db": "chroma|faiss|qdrant",
  "collection": "documents",
  "parameters": {
    "top_k": 10,
    "score_threshold": 0.7,
    "include_metadata": true
  },
  "results": [
    {
      "id": "doc-001",
      "content": "文档内容",
      "metadata": {
        "source": "file.txt",
        "created_at": "2024-01-01"
      },
      "score": 0.95
    }
  ]
}
```

### 5.12 AST 文件搜索数据结构
```json
{
  "search_id": "ast-search-001",
  "timestamp": "2024-01-01T00:00:00Z",
  "language": "python|javascript|typescript|go|java",
  "search_type": "function|class|variable|import|call",
  "query": "function_name",
  "parameters": {
    "exact_match": false,
    "case_sensitive": false,
    "include_body": true,
    "max_depth": 3
  },
  "results": [
    {
      "file_path": "/path/to/file.py",
      "line_number": 10,
      "node_type": "FunctionDef",
      "name": "function_name",
      "signature": "def function_name(arg1, arg2):",
      "docstring": "函数文档字符串",
      "body": "函数体代码",
      "dependencies": ["other_function"],
      "called_by": ["caller_function"]
    }
  ]
}
```

## 6. 非功能需求

### 6.1 可靠性
- 日志持久化，确保不丢失
- 错误处理和异常恢复
- 优雅的降级机制

### 6.2 可维护性
- 清晰的代码结构
- 完善的错误日志
- 便于调试和监控

### 6.3 可扩展性
- 插件化工具系统
- 易于添加新的模型支持
- 支持自定义 Skill 和 MCP

## 7. 交付物

### 7.1 核心功能模块
- [ ] Agent 核心引擎
- [ ] 工具调用系统（glob, bash, agrep, web_search 等）
  - [ ] 文件读取工具（file_read，无需确认）
  - [ ] 文件写入工具（file_write，需要确认）
  - [ ] 文件编辑工具（file_edit，需要确认）
  - [ ] 文件删除工具（file_delete，需要确认）
  - [ ] 文件搜索工具（glob、agrep，无需确认）
  - [ ] 网络搜索工具（web_search，无需确认）
  - [ ] 命令执行工具（bash，需要确认）
- [ ] RAG 工具实现
  - [ ] 向量数据库搜索（Chroma、FAISS、Qdrant）
  - [ ] AST 文件搜索（多语言支持）
- [ ] MCP 协议支持
- [ ] Skills 系统
- [ ] Sub Agent 管理
- [ ] Todo List 系统（文件存储）
- [ ] Planning 系统（任务规划）
  - [ ] 规划生成功能
  - [ ] 规划文件管理
  - [ ] 规划确认与执行
  - [ ] 规划状态管理
  - [ ] 规划与 Todo List 集成
- [ ] 人工交互系统
  - [ ] 确认机制（单次确认和 Always 选项）
  - [ ] 确认级别配置
  - [ ] 白名单和黑名单机制

### 7.2 日志与记忆
- [ ] 日志系统（JSON 格式）
- [ ] 记忆管理系统（长期/短期）
- [ ] 日志统计和分析功能

### 7.3 交互界面
- [ ] 命令行界面（CLI）
- [ ] 后台监控页面
- [ ] 流式输出支持
- [ ] 进度显示功能
- [ ] Markdown 渲染和代码高亮

### 7.4 配置与管理
- [ ] 配置文件系统（config.yaml / .env）
- [ ] 环境变量支持
- [ ] 配置验证机制
- [ ] 数据备份和清理工具
- [ ] 数据导入导出功能

### 7.5 错误处理与容错
- [ ] 超时控制机制（大模型和工具）
- [ ] 重试机制（API 调用和工具调用）
- [ ] 错误恢复机制
- [ ] 降级策略
- [ ] 卡死检测与处理
- [ ] 完善的错误提示系统

### 7.6 监控与告警
- [ ] 性能指标统计
- [ ] 健康检查系统
- [ ] 告警机制

### 7.7 开发与测试
- [ ] 调试模式
- [ ] 测试框架
- [ ] Mock 工具

### 7.8 成本控制
- [ ] Token 统计
- [ ] 成本预估
- [ ] 缓存优化

### 7.9 文档
- [ ] 配置文件示例
- [ ] API 文档
- [ ] 用户手册
- [ ] 开发者文档

## 8. 技术风险

### 8.1 模型相关风险
- 本地模型性能可能受限
- 大模型 API 的稳定性和成本
- 上下文窗口大小限制
- 并发请求的调度策略
- 大模型响应超时和无响应问题

### 8.2 系统稳定性风险
- 工具调用失败导致任务中断
- 长时间运行任务的内存泄漏
- 日志文件过大导致磁盘空间不足
- 配置错误导致系统无法启动

### 8.3 安全风险
- bash 命令执行的安全隐患
- API 密钥泄露风险
- 日志中的敏感信息泄露
- 恶意输入导致的安全问题
- **文件操作风险**：
  - 文件写入和编辑可能导致数据丢失
  - 恶意代码注入到文件中
  - 重要文件的误删除或覆盖
  - 文件权限问题导致操作失败
  - Always 选项可能导致意外操作

### 8.4 性能风险
- 流式输出的延迟问题
- 大量工具调用的性能瓶颈
- 记忆文件过大导致的加载延迟
- 监控页面的实时更新性能

### 8.5 兼容性风险
- 不同模型 API 的兼容性问题
- 不同操作系统（Linux/Mac）的兼容性
- Python 版本兼容性
- 第三方库版本冲突

### 8.6 新功能风险
- **网络搜索风险**：
  - 搜索引擎 API 的稳定性和成本
  - 搜索结果的准确性和时效性
  - 搜索结果的缓存和更新策略
- **Todo List 风险**：
  - 并发修改导致的数据冲突
  - 文件损坏导致任务丢失
  - 任务依赖关系的复杂性
- **人工交互风险**：
  - 用户长时间未响应导致任务阻塞
  - 交互超时处理的合理性
  - 交互记录的隐私保护
- **Planning 风险**：
  - 规划生成的准确性和完整性
  - 规划文件的并发修改冲突
  - 规划执行中的异常处理
  - 规划与 Todo List 的同步问题
  - 用户修改规划后的兼容性问题
- **向量数据库风险**：
  - 向量数据库的存储和查询性能
  - 向量索引的内存占用
  - 向量相似度的准确性
- **AST 搜索风险**：
  - 不同语言 AST 解析的兼容性
  - 大型代码文件的解析性能
  - AST 缓存的一致性

## 9. 优先级规划

### 9.1 第一阶段（核心功能）
- Agent 核心引擎
- 基础工具调用
  - 文件读取工具（file_read，无需确认）
  - 文件搜索工具（glob、agrep，无需确认）
  - 命令执行工具（bash，需要确认）
- 基础日志系统
- 简单的命令行界面
- 基本的超时控制
- 人工交互系统（基础确认和输入）
  - 单次确认机制
  - Always 选项（基础实现）

### 9.2 第二阶段（功能增强）
- 文件写入工具（file_write，需要确认）
- 文件编辑工具（file_edit，需要确认）
- 网络搜索工具
- RAG 工具
  - 向量数据库搜索
  - AST 文件搜索
- Todo List 系统
- Planning 系统（基础功能）
  - 规划生成功能
  - 规划文件管理
  - 规划确认与执行
  - 规划状态管理
- MCP 和 Skills 支持
- Sub Agent 管理
- 记忆管理系统
- 流式输出
- 配置文件系统
- 确认机制增强
  - 确认级别配置
  - 白名单和黑名单机制
  - Always 设置持久化

### 9.3 第三阶段（体验优化）
- 后台监控页面
- 完善的错误处理和重试机制
- 卡死检测与处理
- 进度显示
- Markdown 渲染
- Todo List 高级功能（任务依赖、批量操作）
- Planning 系统增强
  - 规划与 Todo List 集成
  - 规划文件版本对比
  - 规划执行的高级控制（跳过、回退、重试）
  - 规划文件导入导出
- 文件操作优化
  - 文件预览功能
  - 修改前后对比显示
  - 大文件分块处理优化

### 9.4 第四阶段（完善与优化）
- 监控与告警
- 数据管理（备份、清理、导入导出）
- 成本控制
- 开发与测试工具
- 完善的文档
- 向量数据库性能优化
- AST 搜索性能优化
- Planning 系统优化
  - 规划生成算法优化
  - 规划执行性能优化
  - 规划模板和预设
  - 规划历史和回溯
- 确认机制优化
  - 智能确认建议
  - 操作历史记录
  - Always 设置管理界面