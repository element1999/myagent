import subprocess
import time
from typing import Dict, Any, List
from .base_tool import BaseTool

class BashTool(BaseTool):
    def __init__(self, timeout: int = 30, allowed_commands: List[str] = None):
        super().__init__("bash", require_confirmation=True)
        self.timeout = timeout
        self.allowed_commands = allowed_commands or []
    
    def run(self, input_data: Dict[str, Any]) -> str:
        """运行工具"""
        command = input_data.get("command")
        if not command:
            return "错误：缺少命令"
        
        # 检查命令是否在允许列表中
        if self.allowed_commands:
            cmd_name = command.split()[0]
            if cmd_name not in self.allowed_commands:
                return f"错误：命令 {cmd_name} 不在允许列表中"
        
        cwd = input_data.get("cwd", ".")
        shell = input_data.get("shell", True)
        
        try:
            # 执行命令
            start_time = time.time()
            result = subprocess.run(
                command, 
                shell=shell, 
                cwd=cwd, 
                capture_output=True, 
                text=True, 
                timeout=self.timeout
            )
            end_time = time.time()
            
            output = f"退出码：{result.returncode}\n"
            output += f"执行时间：{end_time - start_time:.2f}秒\n"
            
            if result.stdout:
                output += "\n标准输出：\n"
                output += result.stdout
            
            if result.stderr:
                output += "\n标准错误：\n"
                output += result.stderr
            
            return output
        except subprocess.TimeoutExpired:
            return f"错误：命令执行超时（{self.timeout}秒）"
        except Exception as e:
            return f"错误：{str(e)}"
    
    def get_description(self) -> str:
        """获取工具描述"""
        return "执行命令行命令"
    
    def get_parameters(self) -> Dict[str, Any]:
        """获取工具参数"""
        return {
            "type": "object",
            "properties": {
                "command": {
                    "type": "string",
                    "description": "要执行的命令"
                },
                "cwd": {
                    "type": "string",
                    "description": "工作目录"
                },
                "shell": {
                    "type": "boolean",
                    "description": "是否使用shell"
                }
            },
            "required": ["command"]
        }
