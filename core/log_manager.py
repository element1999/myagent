import json
import os
import time
from typing import Dict, Any, Optional

class LogManager:
    def __init__(self, log_dir: str = "./logs"):
        self.log_dir = log_dir
        os.makedirs(self.log_dir, exist_ok=True)
        self.log_file = os.path.join(log_dir, f"agent-{int(time.time())}.json")
        self.logs = []
    
    def log(self, user_input: str, agent_process: Dict[str, Any], final_output: str):
        """记录日志"""
        log_entry = {
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "user_input": user_input,
            "agent_process": agent_process,
            "final_output": final_output
        }
        
        self.logs.append(log_entry)
        self._save_logs()
        
        return log_entry
    
    def log_tool_call(self, tool_name: str, input_data: Dict[str, Any], output_data: Any):
        """记录工具调用"""
        if not self.logs:
            return
        
        if "tool_calls" not in self.logs[-1]["agent_process"]:
            self.logs[-1]["agent_process"]["tool_calls"] = []
        
        tool_call = {
            "tool_name": tool_name,
            "input": input_data,
            "output": output_data,
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        }
        
        self.logs[-1]["agent_process"]["tool_calls"].append(tool_call)
        self._save_logs()
        
        return tool_call
    
    def log_llm_interaction(self, request: str, response: str, model: str):
        """记录大模型交互"""
        if not self.logs:
            return
        
        if "llm_interactions" not in self.logs[-1]["agent_process"]:
            self.logs[-1]["agent_process"]["llm_interactions"] = []
        
        interaction = {
            "request": request,
            "response": response,
            "model": model,
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        }
        
        self.logs[-1]["agent_process"]["llm_interactions"].append(interaction)
        self._save_logs()
        
        return interaction
    
    def _save_logs(self):
        """保存日志到文件"""
        with open(self.log_file, 'w', encoding='utf-8') as f:
            json.dump(self.logs, f, ensure_ascii=False, indent=2)
    
    def get_logs(self) -> list:
        """获取所有日志"""
        return self.logs
    
    def get_latest_log(self) -> Optional[Dict[str, Any]]:
        """获取最新日志"""
        return self.logs[-1] if self.logs else None
    
    def clear_logs(self):
        """清空日志"""
        self.logs = []
        self._save_logs()
