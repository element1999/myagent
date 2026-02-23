# 命令执行工具
from tools.base_tool import BaseTool
from typing import Dict, Any, Optional
import subprocess
import time


class CommandTool(BaseTool):
    """命令执行工具"""
    
    def __init__(self):
        super().__init__()
        self.name = "command"
        self.description = "执行系统命令"
    
    def run(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """执行命令
        
        Args:
            params: 命令参数，包含command、timeout、cwd等
            
        Returns:
            命令执行结果
        """
        start_time = time.time()
        
        try:
            command = params.get('command')
            timeout = params.get('timeout', 30)
            cwd = params.get('cwd')
            
            if not command:
                return {"error": "缺少command参数"}
            
            # 安全检查
            if not self._safety_check(command):
                return {"error": "命令被安全检查拒绝"}
            
            # 执行命令
            process = subprocess.Popen(
                command, 
                shell=True, 
                stdout=subprocess.PIPE, 
                stderr=subprocess.PIPE, 
                text=True,
                cwd=cwd
            )
            
            # 等待命令执行
            stdout, stderr = process.communicate(timeout=timeout)
            
            # 检查返回码
            if process.returncode != 0:
                return {
                    "stdout": stdout,
                    "stderr": stderr,
                    "returncode": process.returncode,
                    "error": f"命令执行失败: {process.returncode}"
                }
            
            return {
                "stdout": stdout,
                "stderr": stderr,
                "returncode": process.returncode,
                "time": time.time() - start_time
            }
        except subprocess.TimeoutExpired:
            process.kill()
            return {"error": "命令执行超时"}
        except Exception as e:
            return {"error": str(e)}
    
    def _safety_check(self, command: str) -> bool:
        """命令安全检查"""
        # 简单的安全检查，防止危险命令
        dangerous_commands = [
            'rm -rf', 'sudo', 'su', 'poweroff', 'reboot',
            'format', 'mkfs', 'dd if=', 'kill -9'
        ]
        
        for dangerous in dangerous_commands:
            if dangerous in command:
                return False
        
        return True
    
    def get_info(self) -> Dict[str, Any]:
        """获取工具信息"""
        info = super().get_info()
        info["params"] = {
            "command": "要执行的命令",
            "timeout": "超时时间（秒）",
            "cwd": "工作目录"
        }
        return info
