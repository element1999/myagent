# 工具管理模块
from typing import Dict, Any, List
from tools.base_tool import BaseTool
from tools.file_read_tool import FileReadTool
from tools.file_write_tool import FileWriteTool
from tools.file_edit_tool import FileEditTool
from tools.file_delete_tool import FileDeleteTool
from tools.command_tool import CommandTool
from tools.ls_tool import LSTool
from tools.web_search_tool import WebSearchTool
from tools.vector_search_tool import VectorSearchTool
from tools.ast_search_tool import ASTSearchTool
from tools.todo_tool import TodoTool
from tools.agrep_tool import AgrepTool
from tools.glob_tool import GlobTool
from tools.mcp_tool import MCPTool
from core.human_interaction import HumanInteraction


class ToolManager:
    """工具管理模块"""
    
    def __init__(self, auto_confirm: bool = False):
        self.tools: Dict[str, BaseTool] = {}
        self.human_interaction = HumanInteraction(auto_confirm=auto_confirm)
        self._register_tools()
    
    def _register_tools(self):
        """注册内置工具"""
        # 注册文件读取工具
        file_read_tool = FileReadTool()
        self.tools[file_read_tool.name] = file_read_tool
        
        # 注册文件写入工具
        file_write_tool = FileWriteTool()
        self.tools[file_write_tool.name] = file_write_tool
        
        # 注册文件编辑工具
        file_edit_tool = FileEditTool()
        self.tools[file_edit_tool.name] = file_edit_tool
        
        # 注册文件删除工具
        file_delete_tool = FileDeleteTool()
        self.tools[file_delete_tool.name] = file_delete_tool
        
        # 注册命令执行工具
        command_tool = CommandTool()
        self.tools[command_tool.name] = command_tool
        
        # 注册LS工具
        ls_tool = LSTool()
        self.tools[ls_tool.name] = ls_tool
        
        # 注册网络搜索工具
        web_search_tool = WebSearchTool()
        self.tools[web_search_tool.name] = web_search_tool
        
        # 注册向量搜索工具
        vector_search_tool = VectorSearchTool()
        self.tools[vector_search_tool.name] = vector_search_tool
        
        # 注册AST搜索工具
        ast_search_tool = ASTSearchTool()
        self.tools[ast_search_tool.name] = ast_search_tool
        
        # 注册Todo工具
        todo_tool = TodoTool()
        self.tools[todo_tool.name] = todo_tool
        
        # 注册agrep工具
        agrep_tool = AgrepTool()
        self.tools[agrep_tool.name] = agrep_tool
        
        # 注册glob工具
        glob_tool = GlobTool()
        self.tools[glob_tool.name] = glob_tool
        
        # 注册MCP工具
        mcp_tool = MCPTool()
        self.tools[mcp_tool.name] = mcp_tool
    
    def register_tool(self, tool: BaseTool):
        """注册自定义工具"""
        self.tools[tool.name] = tool
    
    def get_tool(self, tool_name: str) -> BaseTool:
        """获取工具实例"""
        return self.tools.get(tool_name)
    
    def list_tools(self) -> List[Dict[str, Any]]:
        """列出所有工具信息"""
        tools_info = []
        for tool in self.tools.values():
            tools_info.append(tool.get_info())
        return tools_info
    
    def run_tool(self, tool_name: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """执行工具"""
        tool = self.get_tool(tool_name)
        if not tool:
            return {"error": f"工具不存在: {tool_name}"}
        
        # 获取文件路径（如果有）
        file_path = params.get('file_path', '')
        
        # 构建确认消息
        if tool_name == "file_read":
            confirm_message = f"是否读取文件: {file_path}"
        elif tool_name == "file_write":
            confirm_message = f"是否写入文件: {file_path}"
        elif tool_name == "file_edit":
            confirm_message = f"是否编辑文件: {file_path}"
        elif tool_name == "file_delete":
            confirm_message = f"是否删除文件: {file_path}"
        elif tool_name == "command":
            confirm_message = f"是否执行命令: {params.get('command', '')}"
        else:
            confirm_message = f"是否执行 {tool_name} 操作"
        
        # 确认操作
        if not self.human_interaction.confirm(confirm_message, tool_name, file_path):
            return {"error": "操作被用户拒绝"}
        
        try:
            return tool.run(params)
        except Exception as e:
            return {"error": f"工具执行失败: {str(e)}"}
    
    def get_human_interaction(self) -> HumanInteraction:
        """获取人工交互实例"""
        return self.human_interaction
