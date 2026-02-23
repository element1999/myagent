# Agent核心引擎
from typing import Dict, Any, List, Optional
import json
import time
import os
from tools.tool_manager import ToolManager
from core.config_manager import ConfigManager
from core.llm_manager import LLMManager, LLMConfig, Message, Tool, ToolCall, LLMResponse
from core.memory_manager import MemoryManager, ToolCall as MemoryToolCall
from core.planning import TaskPlanner, TaskPlan, Task


class Agent:
    """Agent核心引擎"""
    
    def __init__(self, auto_confirm: bool = False):
        # 初始化配置管理器
        self.config_manager = ConfigManager()
        # 初始化工具管理器
        self.tool_manager = ToolManager(auto_confirm=auto_confirm)
        # 初始化对话历史
        self.conversation_history: List[Message] = []
        # 初始化系统提示
        self.system_prompt = self._get_system_prompt()
        # 初始化LLM管理器
        self.llm_manager = self._init_llm_manager()
        # 初始化记忆管理器
        self.memory_manager = self._init_memory_manager()
        # 初始化任务规划器
        self.task_planner = TaskPlanner(self)
        # 开始新会话
        self.session_id = self.memory_manager.start_session()
    
    def _get_system_prompt(self) -> str:
        """获取系统提示"""
        # 动态获取工具列表
        tools_info = self.tool_manager.list_tools()
        
        # 构建工具描述
        tools_description = "你可以使用以下工具：\n"
        for i, tool_info in enumerate(tools_info, 1):
            tools_description += f"{i}. {tool_info['name']}: {tool_info['description']}\n"
            if tool_info.get('params'):
                tools_description += "   参数：\n"
                for param_name, param_desc in tool_info['params'].items():
                    tools_description += f"   - {param_name}: {param_desc}\n"
            tools_description += "\n"
        
        return """你是一个智能代理系统（MyAgent），可以执行各种任务。

""" + tools_description + """
当你需要执行任务时，你应该：
1. 分析用户的请求
2. 决定是否需要使用工具
3. 如果需要使用工具，生成工具调用格式
4. 执行工具调用
5. 根据工具执行结果生成响应

工具调用格式：
```json
{"toolcall": {"thought": "思考过程", "name": "工具名称", "params": {"参数1": "值1", "参数2": "值2"}}}
```

普通响应格式：
```
直接输出响应内容
```
"""

    def _init_llm_manager(self) -> LLMManager:
        """初始化LLM管理器"""
        # 从配置中获取LLM相关配置
        model_config = self.config_manager.get_config().model
        
        # 创建LLMConfig对象
        llm_config = LLMConfig(
            api_key=model_config.api_key,
            base_url=model_config.base_url,
            model_name=model_config.model,
            timeout=model_config.timeout,
            max_retries=model_config.max_retries
        )
        
        # 创建并返回LLMManager对象
        return LLMManager(config=llm_config)
    
    def _init_memory_manager(self) -> MemoryManager:
        """初始化记忆管理器"""
        # 构建记忆存储路径
        memory_path = os.path.join(
            os.path.dirname(__file__), 
            "..", 
            "memory"
        )
        
        # 创建MemoryManager对象
        return MemoryManager(root_path=memory_path)
    
    def add_message(self, role: str, content: str, tool_call_id: str = None):
        """添加对话消息"""
        message = Message(
            role=role,
            content=content,
            tool_call_id=tool_call_id
        )
        self.conversation_history.append(message)
    
    def process_message(self, message: str) -> str:
        """处理用户消息"""
        # 生成响应
        response = self._generate_response(message)
        
        # 记录对话
        self.memory_manager.add_turn(message, response)
        
        # 提取候选记忆
        self.memory_manager.extract_candidates()
        
        # 自动归档高置信度候选
        self.memory_manager.auto_archive()
        
        return response
    
    def _generate_response(self, user_input: str) -> str:
        """生成响应"""
        try:
            # 获取上下文
            context = self.memory_manager.get_context_for_llm(user_input)
            
            # 构建消息
            messages = [
                Message(role="system", content=self.system_prompt + context),
                Message(role="user", content=user_input)
            ]
            
            # 调用大模型生成响应
            response = self.llm_manager.generate(messages)
            
            return response
        except Exception as e:
            # 发生错误时返回错误信息
            return f"大模型调用失败: {str(e)}"
    
    def execute_tool_call(self, toolcall: Dict[str, Any]) -> Dict[str, Any]:
        """执行工具调用"""
        try:
            # 转换为ToolCall对象
            tool_call_obj = ToolCall(**toolcall)
            
            # 执行工具
            result = self.tool_manager.run_tool(tool_call_obj.name, tool_call_obj.params)
            
            # 转换为MemoryToolCall格式
            memory_tool_call = MemoryToolCall(
                name=tool_call_obj.name,
                params=tool_call_obj.params,
                result=result
            )
            
            # 记录工具使用
            self.memory_manager.update_scratchpad(
                f"工具调用: {tool_call_obj.name}\n参数: {json.dumps(tool_call_obj.params, ensure_ascii=False)}\n结果: {json.dumps(result, ensure_ascii=False)}"
            )
            
            # 特殊处理：如果是读取 claude.md 文件，将内容添加到长期记忆
            if tool_call_obj.name == "file_read" and "success" in result:
                file_path = result.get("file_path", "")
                # 检查是否是 claude.md 文件
                if os.path.basename(file_path) == "claude.md":
                    # 将 claude.md 的内容添加到长期记忆
                    content = result.get("content", "")
                    if content:
                        self.memory_manager.add_candidate(
                            content=f"项目摘要 (claude.md): {content[:1000]}...",
                            category="project_claude",
                            confidence=0.95,
                            source={"type": "file_read", "path": file_path}
                        )
            
            return result
        except Exception as e:
            return {"error": f"工具调用失败: {str(e)}"}
    
    def get_conversation_history(self) -> List[Dict[str, Any]]:
        """获取对话历史"""
        # 转换Message对象为字典
        return [msg.model_dump() for msg in self.conversation_history]
    
    def clear_conversation(self):
        """清除对话历史"""
        self.conversation_history = []
        self.session_id = self.memory_manager.start_session()
    
    def create_task_plan(self, task_description: str) -> TaskPlan:
        """创建任务计划"""
        return self.task_planner.create_plan(task_description)
    
    def execute_task_plan(self, plan_id: str) -> Dict[str, Any]:
        """执行任务计划"""
        plan = self.task_planner.load_plan(plan_id)
        if not plan:
            return {"error": f"计划不存在: {plan_id}"}
        return self.task_planner.execute_plan(plan)
    
    def list_task_plans(self) -> List[TaskPlan]:
        """列出所有任务计划"""
        return self.task_planner.list_plans()
    
    def load_task_plan(self, plan_id: str) -> Optional[TaskPlan]:
        """加载任务计划"""
        return self.task_planner.load_plan(plan_id)
    
    def refresh_knowledge(self, directory: str = "knowledge"):
        """刷新知识库，加载指定目录下的所有文档到向量数据库
        
        Args:
            directory: 知识库目录路径，默认为当前目录下的knowledge目录
        
        Returns:
            加载的文档数量
        """
        try:
            # 获取向量搜索工具
            vector_search_tool = self.tool_manager.get_tool("vectorsearch")
            if not vector_search_tool:
                print("向量搜索工具未找到")
                return 0
            
            # 构建完整的目录路径
            if not os.path.isabs(directory):
                directory = os.path.join(os.getcwd(), directory)
            
            print(f"正在从目录加载文档: {directory}")
            
            # 清空现有数据库
            vector_search_tool.clear_database()
            
            # 加载文档
            loaded_count = vector_search_tool.load_documents_from_directory(directory)
            
            return loaded_count
        except Exception as e:
            print(f"刷新知识库失败: {e}")
            return 0
    
    def end_session(self):
        """结束会话"""
        self.memory_manager.end_session()
        self.clear_conversation()
