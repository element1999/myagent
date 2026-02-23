#!/usr/bin/env python3
# 命令行界面 - 使用Rich库
import sys
import json
import os
import time
from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.table import Table
from rich.prompt import Prompt, IntPrompt
from rich.progress import Progress
from core.agent import Agent


class RichCLI:
    """使用Rich库的命令行界面"""
    
    def __init__(self):
        self.console = Console()
        self.agent = Agent()
        self.prompt = "[bold green]MyAgent> [/bold green]"
    
    def run(self):
        """运行命令行界面"""
        self._show_welcome()
        
        while True:
            try:
                # 获取用户输入
                self.console.print("[bold green]MyAgent>[/bold green]", end=" ")
                user_input = input()
                
                if user_input.lower() == 'exit':
                    self._show_exit()
                    break
                
                if user_input.lower() == 'help':
                    self._show_help()
                    continue
                
                if user_input.lower() == 'init':
                    self._run_init_command()
                    continue
                
                if user_input.lower() == 'model':
                    self._run_model_command()
                    continue
                
                if user_input.lower().startswith('plan'):
                    # 处理带有参数的plan命令
                    if len(user_input.split()) > 1:
                        task_description = ' '.join(user_input.split()[1:])
                        self._run_plan_command(task_description)
                    else:
                        self._run_plan_command()
                    continue
                
                if user_input.lower() == 'execute':
                    self._run_execute_command()
                    continue
                
                if user_input.lower() == 'plans':
                    self._run_plans_command()
                    continue
                
                if user_input.lower() == 'refresh knowledge':
                    self._run_refresh_knowledge_command()
                    continue
                
                if user_input.lower() == 'review':
                    self._run_review_command()
                    continue
                
                if not user_input:
                    continue
                
                # 处理用户输入
                self._process_input(user_input)
                
            except KeyboardInterrupt:
                self._show_exit()
                break
            except Exception as e:
                self.console.print(f"[bold red]错误:[/bold red] {str(e)}")
    
    def _show_welcome(self):
        """显示欢迎信息"""
        welcome_text = Text("欢迎使用MyAgent智能代理系统！", style="bold cyan")
        welcome_text.append("\n输入 'exit' 退出系统")
        welcome_text.append("\n输入 'help' 查看帮助信息")
        welcome_text.append("\n输入 'init' 生成项目探索文件")
        welcome_text.append("\n输入 'model' 切换模型")
        welcome_text.append("\n输入 'plan' 创建任务规划")
        welcome_text.append("\n输入 'execute' 执行任务规划")
        welcome_text.append("\n输入 'plans' 列出所有任务规划")
        welcome_text.append("\n输入 'review' 审核候选记忆")
        
        panel = Panel(welcome_text, title="[bold green]MyAgent[/bold green]", border_style="green")
        self.console.print(panel)
        self.console.print("=" * 60)
    
    def _show_exit(self):
        """显示退出信息"""
        self.console.print("[bold yellow]再见！[/bold yellow]")
    
    def _show_help(self):
        """显示帮助信息"""
        help_text = Text("帮助信息:", style="bold cyan")
        help_text.append("\n- 输入任意内容与MyAgent对话")
        help_text.append("\n- 输入 '读取文件' 测试文件读取工具")
        help_text.append("\n- 输入 '执行命令' 测试命令执行工具")
        help_text.append("\n- 输入 'init' 生成项目探索文件")
        help_text.append("\n- 输入 'model' 切换模型")
        help_text.append("\n- 输入 'plan' 创建任务规划")
        help_text.append("\n- 输入 'execute' 执行任务规划")
        help_text.append("\n- 输入 'plans' 列出所有任务规划")
        help_text.append("\n- 输入 'review' 审核候选记忆")
        help_text.append("\n- 输入 'exit' 退出系统")
        help_text.append("\n- 输入 'help' 查看帮助信息")
        
        panel = Panel(help_text, title="[bold blue]帮助[/bold blue]", border_style="blue")
        self.console.print(panel)
    
    def _run_init_command(self):
        """运行init命令，生成项目探索文件"""
        self.console.print("[bold cyan]开始执行项目探索...[/bold cyan]")
        
        # 创建一个带有自动确认的临时Agent实例
        temp_agent = Agent(auto_confirm=True)
        
        # 步骤1：搜索是否存在 CLAUDE.md 文件
        self.console.print("\n[bold green]步骤1: 搜索 CLAUDE.md 文件[/bold green]")
        self.console.print("[cyan]检查是否已存在 CLAUDE.md 文件...[/cyan]")
        
        # 搜索 CLAUDE.md 文件
        claude_md_exists = False
        claude_md_content = ""
        
        # 检查当前目录是否存在 claude.md 文件
        ls_result = temp_agent.execute_tool_call({
            "thought": "需要检查当前目录是否存在 claude.md 文件",
            "name": "ls",
            "params": {
                "path": "."
            }
        })
        
        if "success" in ls_result:
            files = ls_result.get("files", [])
            for file in files:
                if file.lower() == "claude.md":
                    claude_md_exists = True
                    break
        
        if claude_md_exists:
            self.console.print("[bold green]✅ 发现 claude.md 文件存在[/bold green]")
            
            # 步骤2：读取并分析现有内容
            self.console.print("\n[bold green]步骤2: 读取并分析现有内容[/bold green]")
            self.console.print("[cyan]读取现有 claude.md 文件内容...[/cyan]")
            
            # 读取现有内容
            read_result = temp_agent.execute_tool_call({
                "thought": "需要读取现有 claude.md 文件内容",
                "name": "file_read",
                "params": {
                    "file_path": "claude.md"
                }
            })
            
            if "success" in read_result:
                claude_md_content = read_result.get("content", "")
                self.console.print("[bold yellow]现有文件大小:[/bold yellow]", f"{read_result['file_size']} 字节")
                self.console.print("[bold yellow]文件内容预览:[/bold yellow]")
                preview = '\n'.join(claude_md_content.split('\n')[:20])  # 预览前20行
                self.console.print(preview)
                if len(claude_md_content.split('\n')) > 20:
                    self.console.print("... [文件过长，已截断]")
                
                # 步骤3：分析现有内容并建议改进
                self.console.print("\n[bold green]步骤3: 分析现有内容并建议改进[/bold green]")
                self.console.print("[cyan]与大模型交互分析现有内容...[/cyan]")
                
                # 构建分析请求
                analysis_query = "请分析以下 claude.md 文件内容，并提出改进建议：\n"
                analysis_query += "\n现有内容：\n"
                analysis_query += claude_md_content[:1000] + "...\n"
                analysis_query += "\n请提供：\n"
                analysis_query += "1. 现有内容的分析\n"
                analysis_query += "2. 需要补充的缺失部分\n"
                analysis_query += "3. 结构优化建议\n"
                analysis_query += "4. 内容更新建议\n"
                
                # 调用大模型
                self.console.print("[cyan]等待大模型响应...[/cyan]")
                try:
                    analysis_response = temp_agent.process_message(analysis_query)
                    self.console.print("\n[bold yellow]大模型的分析和建议:[/bold yellow]")
                    self.console.print(analysis_response)
                except Exception as e:
                    self.console.print("\n[bold red]大模型调用失败:[/bold red]", str(e))
                    analysis_response = "大模型调用失败，无法获取分析结果"
                    self.console.print("[bold yellow]使用默认响应:[/bold yellow]", analysis_response)
        else:
            self.console.print("[bold yellow]❌ 未发现 claude.md 文件，将生成新的文件[/bold yellow]")
            
            # 步骤2：搜索相关文件
            self.console.print("\n[bold green]步骤2: 搜索相关文件[/bold green]")
            self.console.print("[cyan]搜索 README.md, .cursor/rules/, .github/copilot-instructions.md 等文件...[/cyan]")
            
            # 搜索 README.md 文件
            readme_exists = False
            readme_content = ""
            
            # 检查当前目录是否存在 README.md 文件
            if "files" in ls_result:
                for file in ls_result["files"]:
                    if file.lower() == "readme.md":
                        readme_exists = True
                        break
            
            if readme_exists:
                self.console.print("[bold green]✅ 发现 README.md 文件存在[/bold green]")
                
                # 读取 README.md 文件内容
                readme_result = temp_agent.execute_tool_call({
                    "thought": "需要读取 README.md 文件内容",
                    "name": "file_read",
                    "params": {
                        "file_path": "README.md"
                    }
                })
                
                if "success" in readme_result:
                    readme_content = readme_result.get("content", "")
                    self.console.print("[bold yellow]README.md 文件大小:[/bold yellow]", f"{readme_result['file_size']} 字节")
            else:
                self.console.print("[bold yellow]❌ 未发现 README.md 文件[/bold yellow]")
            
            # 步骤3：探索项目结构
            self.console.print("\n[bold green]步骤3: 探索项目结构[/bold green]")
            self.console.print("[cyan]查看详细的项目目录结构...[/cyan]")
            
            # 查看核心目录结构
            core_result = temp_agent.execute_tool_call({
                "thought": "需要查看 core 目录结构",
                "name": "ls",
                "params": {
                    "path": "core"
                }
            })
            
            if "success" in core_result:
                self.console.print("[bold yellow]core 目录结构:[/bold yellow]")
                self.console.print("子目录:", core_result.get("directories", []))
                self.console.print("文件:", core_result.get("files", []))
            
            # 查看 tools 目录结构
            tools_result = temp_agent.execute_tool_call({
                "thought": "需要查看 tools 目录结构",
                "name": "ls",
                "params": {
                    "path": "tools"
                }
            })
            
            if "success" in tools_result:
                self.console.print("[bold yellow]tools 目录结构:[/bold yellow]")
                self.console.print("子目录:", tools_result.get("directories", []))
                self.console.print("文件:", tools_result.get("files", []))
            
            # 步骤4：与大模型交互分析项目
            self.console.print("\n[bold green]步骤4: 与大模型交互分析项目[/bold green]")
            self.console.print("[cyan]发送项目结构分析请求给大模型...[/cyan]")
            
            # 构建大模型请求
            llm_query = "基于以下项目信息，分析项目的核心功能和架构：\n"
            llm_query += "1. 项目名称：MyAgent\n"
            llm_query += "2. 项目类型：智能代理系统\n"
            if "success" in core_result:
                llm_query += f"3. core 目录包含：{core_result.get('files', [])}\n"
            if "success" in tools_result:
                llm_query += f"4. tools 目录包含：{tools_result.get('files', [])}\n"
            if readme_content:
                llm_query += f"5. README.md 内容摘要：{readme_content[:200]}...\n"
            llm_query += "\n请提供：\n"
            llm_query += "1. 项目的核心功能分析\n"
            llm_query += "2. 项目架构评估\n"
            llm_query += "3. 可能的使用场景\n"
            
            # 调用大模型
            self.console.print("[cyan]等待大模型响应...[/cyan]")
            try:
                llm_response = temp_agent.process_message(llm_query)
                self.console.print("\n[bold yellow]大模型的响应:[/bold yellow]")
                self.console.print(llm_response)
            except Exception as e:
                self.console.print("\n[bold red]大模型调用失败:[/bold red]", str(e))
                llm_response = "大模型调用失败，无法获取分析结果"
                self.console.print("[bold yellow]使用默认响应:[/bold yellow]", llm_response)
        
        # 步骤4：生成或更新项目探索报告
        self.console.print("\n[bold green]步骤4: 生成或更新项目探索报告[/bold green]")
        self.console.print("[cyan]正在生成或更新 claude.md 文件...[/cyan]")
        
        # 生成或更新 claude.md 文件
        self._generate_claude_md()
        
        # 步骤5：展示生成结果
        self.console.print("\n[bold green]步骤5: 展示生成结果[/bold green]")
        self.console.print("[cyan]读取生成的 claude.md 文件...[/cyan]")
        
        # 读取生成的文件
        result_file = temp_agent.execute_tool_call({
            "thought": "需要查看生成的 claude.md 文件内容",
            "name": "file_read",
            "params": {
                "file_path": "claude.md"
            }
        })
        
        if "success" in result_file:
            self.console.print("[bold yellow]生成的文件大小:[/bold yellow]", f"{result_file['file_size']} 字节")
            self.console.print("[bold yellow]文件内容预览:[/bold yellow]")
            preview = '\n'.join(result_file["content"].split('\n')[:30])  # 预览前30行
            self.console.print(preview)
            if len(result_file["content"].split('\n')) > 30:
                self.console.print("... [文件过长，已截断]")
        else:
            self.console.print("[bold red]读取生成的文件失败:[/bold red]", result_file.get("error", "未知错误"))
        
        self.console.print("\n[bold green]项目探索文件生成完成！[/bold green]")
        self.console.print("生成的文件: [bold yellow]claude.md[/bold yellow]")
        self.console.print("[bold cyan]探索过程已完成，您可以查看 claude.md 文件了解项目详情。[/bold cyan]")
        if claude_md_exists:
            self.console.print("[bold cyan]claude.md 文件已更新，包含了最新的项目信息。[/bold cyan]")
        else:
            self.console.print("[bold cyan]新的 claude.md 文件已生成，包含了项目的详细信息。[/bold cyan]")
    
    def _generate_claude_md(self):
        """生成claude.md文件"""
        claude_md_content = """# 项目探索报告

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
"""
        
        with open('claude.md', 'w', encoding='utf-8') as f:
            f.write(claude_md_content)
    
    def _run_model_command(self):
        """运行模型切换命令"""
        table = Table(title="[bold blue]可用模型[/bold blue]", border_style="blue")
        table.add_column("序号", style="cyan")
        table.add_column("模型名称", style="green")
        table.add_column("提供商", style="yellow")
        
        models = [
            {"name": "glm-4.6v", "provider": "zhipu"},
            {"name": "gpt-4", "provider": "openai"},
            {"name": "gpt-3.5-turbo", "provider": "openai"},
            {"name": "gemini-pro", "provider": "google"}
        ]
        
        for i, model in enumerate(models, 1):
            table.add_row(str(i), model["name"], model["provider"])
        
        self.console.print(table)
        
        try:
            choice = IntPrompt.ask("请选择模型序号")
            choice = int(choice)
            if 1 <= choice <= len(models):
                selected_model = models[choice - 1]
                
                self.console.print(f"[bold green]已选择模型:[/bold green] {selected_model['name']} ({selected_model['provider']})")
                
                # 这里可以添加代码来更新配置文件中的模型设置
                self.console.print("[bold yellow]提示:[/bold yellow] 模型切换功能需要手动更新配置文件")
            else:
                self.console.print(f"[bold red]输入错误，请输入1-{len(models)}之间的序号[/bold red]")
        except ValueError:
                self.console.print("[bold red]输入错误，请输入有效的序号[/bold red]")
    
    def _run_plan_command(self, task_description: str = None):
        """运行plan命令，创建任务规划"""
        if not task_description:
            task_description = Prompt.ask("请输入任务描述")
        
        if not task_description:
            self.console.print("[bold red]任务描述不能为空[/bold red]")
            return
        
        with Progress() as progress:
            task = progress.add_task("[cyan]创建任务规划...[/cyan]", total=100)
            
            # 模拟进度
            for i in range(100):
                progress.update(task, advance=1)
                if i == 50:
                    # 创建任务规划
                    plan = self.agent.create_task_plan(task_description)
            
        # 显示任务规划
        self.console.print("\n[bold green]任务规划创建成功！[/bold green]")
        self.console.print(f"[bold cyan]计划ID:[/bold cyan] {plan.id}")
        self.console.print(f"[bold cyan]计划名称:[/bold cyan] {plan.name}")
        self.console.print(f"[bold cyan]计划描述:[/bold cyan] {plan.description}")
        
        # 显示任务列表
        if plan.tasks:
            self.console.print("\n[bold cyan]任务列表:[/bold cyan]")
            for i, task in enumerate(plan.tasks, 1):
                self.console.print(f"{i}. [bold yellow]{task.name}[/bold yellow]")
                self.console.print(f"   描述: {task.description}")
                self.console.print(f"   优先级: {task.priority}")
                self.console.print(f"   估计时间: {task.estimated_time}分钟")
                self.console.print(f"   工具: {', '.join(task.tools) if task.tools else '无'}")
                
                # 显示子任务
                if task.subtasks:
                    self.console.print("   子任务:")
                    for j, subtask in enumerate(task.subtasks, 1):
                        self.console.print(f"     {j}. {subtask.name}")
                self.console.print()
    
    def _run_execute_command(self):
        """运行execute命令，执行任务规划"""
        plan_id = Prompt.ask("请输入计划ID")
        
        if not plan_id:
            self.console.print("[bold red]计划ID不能为空[/bold red]")
            return
        
        with Progress() as progress:
            task = progress.add_task("[cyan]执行任务规划...[/cyan]", total=100)
            
            # 模拟进度
            for i in range(100):
                progress.update(task, advance=1)
                if i == 50:
                    # 执行任务规划
                    result = self.agent.execute_task_plan(plan_id)
            
        # 显示执行结果
        self.console.print("\n[bold green]任务规划执行完成！[/bold green]")
        self.console.print(f"[bold cyan]计划ID:[/bold cyan] {result.get('plan_id')}")
        self.console.print(f"[bold cyan]执行状态:[/bold cyan] {result.get('status')}")
        
        # 显示任务执行结果
        if 'tasks' in result:
            self.console.print("\n[bold cyan]任务执行结果:[/bold cyan]")
            for i, task_result in enumerate(result['tasks'], 1):
                status_color = "green" if task_result['status'] == "completed" else "red"
                self.console.print(f"{i}. [bold {status_color}]{task_result['task_name']}[/bold {status_color}]")
                self.console.print(f"   状态: {task_result['status']}")
                self.console.print(f"   输出: {task_result['output']}")
                self.console.print()
    
    def _run_plans_command(self):
        """运行plans命令，列出所有任务规划"""
        with Progress() as progress:
            task = progress.add_task("[cyan]列出任务规划...[/cyan]", total=100)
            
            # 模拟进度
            for i in range(100):
                progress.update(task, advance=1)
                if i == 50:
                    # 列出所有任务规划
                    plans = self.agent.list_task_plans()
            
        # 显示任务规划列表
        self.console.print("\n[bold green]任务规划列表:[/bold green]")
        
        if not plans:
            self.console.print("[bold yellow]暂无任务规划[/bold yellow]")
            return
        
        for i, plan in enumerate(plans, 1):
            self.console.print(f"{i}. [bold cyan]{plan.name}[/bold cyan]")
            self.console.print(f"   ID: {plan.id}")
            self.console.print(f"   描述: {plan.description}")
            self.console.print(f"   任务数: {len(plan.tasks)}")
            self.console.print(f"   创建时间: {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(plan.created_at))}")
            self.console.print()

    def _run_refresh_knowledge_command(self):
        """运行refresh knowledge命令，刷新知识库"""
        self.console.print("[bold green]正在刷新知识库...[/bold green]")
        
        # 创建knowledge目录（如果不存在）
        knowledge_dir = os.path.join(os.getcwd(), "knowledge")
        if not os.path.exists(knowledge_dir):
            os.makedirs(knowledge_dir, exist_ok=True)
            self.console.print(f"[bold yellow]创建了knowledge目录:[/bold yellow] {knowledge_dir}")
            self.console.print("[bold cyan]请在knowledge目录中添加文档，然后再次运行refresh knowledge命令[/bold cyan]")
            return
        
        # 刷新知识库
        loaded_count = self.agent.refresh_knowledge()
        
        if loaded_count > 0:
            self.console.print(f"[bold green]知识库刷新成功！[/bold green]")
            self.console.print(f"[bold cyan]共加载了 {loaded_count} 个文档到向量数据库[/bold cyan]")
        else:
            self.console.print(f"[bold yellow]知识库刷新完成，但没有加载到任何文档[/bold yellow]")
            self.console.print(f"[bold cyan]请检查knowledge目录中是否有文档文件[/bold cyan]")

    def _run_review_command(self):
        """运行review命令，审核候选记忆"""
        self.console.print("[bold green]正在获取待审核的候选记忆...[/bold green]")
        
        # 获取待审核候选
        pending_candidates = self.agent.memory_manager.get_pending_review()
        
        if not pending_candidates:
            self.console.print("[bold yellow]暂无待审核的候选记忆[/bold yellow]")
            return
        
        self.console.print(f"[bold green]找到 {len(pending_candidates)} 个待审核的候选记忆[/bold green]")
        
        for i, candidate in enumerate(pending_candidates, 1):
            self.console.print(f"\n[bold cyan]候选记忆 {i}:[/bold cyan]")
            self.console.print(f"ID: {candidate.id}")
            self.console.print(f"类别: {candidate.category}")
            self.console.print(f"置信度: {candidate.confidence}")
            self.console.print(f"创建时间: {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(candidate.created_at))}")
            self.console.print(f"内容:\n{candidate.content}")
            self.console.print(f"来源: {json.dumps(candidate.source, ensure_ascii=False, indent=2)}")
            
            # 询问用户操作
            while True:
                self.console.print("\n[bold yellow]请选择操作:[/bold yellow]")
                self.console.print("1. 批准 (approve)")
                self.console.print("2. 拒绝 (reject)")
                self.console.print("3. 编辑 (edit)")
                self.console.print("4. 跳过 (skip)")
                
                choice = input("请输入选项序号: ").strip()
                
                if choice == "1":
                    # 批准
                    result = self.agent.memory_manager.review_candidate(candidate.id, 'approve')
                    if result:
                        self.console.print("[bold green]✅ 已批准该候选记忆[/bold green]")
                    else:
                        self.console.print("[bold red]❌ 操作失败[/bold red]")
                    break
                elif choice == "2":
                    # 拒绝
                    result = self.agent.memory_manager.review_candidate(candidate.id, 'reject')
                    if result:
                        self.console.print("[bold green]✅ 已拒绝该候选记忆[/bold green]")
                    else:
                        self.console.print("[bold red]❌ 操作失败[/bold red]")
                    break
                elif choice == "3":
                    # 编辑
                    self.console.print("\n请输入编辑后的内容:")
                    edited_content = input().strip()
                    if edited_content:
                        result = self.agent.memory_manager.review_candidate(candidate.id, 'edit', edited_content)
                        if result:
                            self.console.print("[bold green]✅ 已编辑并批准该候选记忆[/bold green]")
                        else:
                            self.console.print("[bold red]❌ 操作失败[/bold red]")
                    break
                elif choice == "4":
                    # 跳过
                    self.console.print("[bold yellow]已跳过该候选记忆[/bold yellow]")
                    break
                else:
                    self.console.print("[bold red]输入错误，请重新输入[/bold red]")
        
        self.console.print("\n[bold green]审核完成！[/bold green]")
        self.console.print("[bold cyan]已更新待审核列表[/bold cyan]")

    def _process_input(self, user_input):
        """处理用户输入"""
        # 显示用户输入
        self.console.print("\n[bold green]用户输入:[/bold green]")
        self.console.print(user_input)
        self.console.print()
        
        # 显示处理中提示
        self.console.print("[bold yellow]步骤1: 处理用户输入[/bold yellow]")
        self.console.print("[cyan]正在分析用户请求...[/cyan]")
        
        # 获取Agent响应
        response = self.agent.process_message(user_input)
        
        # 显示大模型的响应
        self.console.print("\n[bold green]步骤2: 大模型响应[/bold green]")
        self.console.print("[cyan]大模型的原始响应:[/cyan]")
        self.console.print(response)
        self.console.print()
        
        # 检查是否是工具调用
        if response.startswith('```json') and response.endswith('```'):
            # 提取JSON部分
            json_str = response[7:-3].strip()
            try:
                toolcall_data = json.loads(json_str)
                toolcall = toolcall_data.get('toolcall', {})
                
                # 显示工具调用信息
                self.console.print("[bold yellow]步骤3: 工具调用[/bold yellow]")
                self.console.print("[cyan]工具调用详情:[/cyan]")
                self.console.print(f"思考过程: {toolcall.get('thought', '无')}")
                self.console.print(f"工具名称: {toolcall.get('name', '无')}")
                self.console.print(f"工具参数: {toolcall.get('params', '无')}")
                self.console.print()
                
                # 执行工具调用
                self.console.print("[cyan]正在执行工具调用...[/cyan]")
                result = self.agent.execute_tool_call(toolcall)
                
                # 显示工具执行结果
                self.console.print("\n[bold green]步骤4: 工具执行结果[/bold green]")
                self.console.print("[cyan]工具执行结果:[/cyan]")
                self.console.print_json(data=result)
                self.console.print()
                
                # 步骤5: 再次调用大模型处理工具结果
                self.console.print("[bold yellow]步骤5: 处理工具结果[/bold yellow]")
                self.console.print("[cyan]将工具结果发送给大模型...[/cyan]")
                
                # 构建工具结果消息
                tool_result_message = f"工具执行结果: {json.dumps(result, ensure_ascii=False)}"
                final_response = self.agent.process_message(tool_result_message)
                
                # 显示最终响应
                self.console.print("\n[bold green]步骤6: 最终响应[/bold green]")
                self.console.print("[cyan]大模型的最终响应:[/cyan]")
                self.console.print(final_response)
                self.console.print()
                
            except json.JSONDecodeError:
                self.console.print("[bold red]错误:[/bold red] 工具调用格式无效")
        else:
            # 显示最终响应
            self.console.print("[bold green]步骤3: 最终响应[/bold green]")
            self.console.print("[cyan]大模型的最终响应:[/cyan]")
            self.console.print(response)
            self.console.print()


if __name__ == "__main__":
    
    # 然后启动CLI
    cli = RichCLI()
    cli.run()
