# 文件读取工具
from tools.base_tool import BaseTool
from typing import Dict, Any
import os


class FileReadTool(BaseTool):
    """文件读取工具"""
    
    def __init__(self):
        super().__init__()
        self.name = "file_read"
        self.description = "读取文件内容，支持分块读取大文件"
    
    def run(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """执行文件读取"""
        try:
            file_path = params.get('file_path')
            if not file_path:
                return {"error": "缺少file_path参数"}
            
            if not os.path.exists(file_path):
                return {"error": f"文件不存在: {file_path}"}
            
            if not os.path.isfile(file_path):
                return {"error": f"路径不是文件: {file_path}"}
            
            # 检查文件大小
            file_size = os.path.getsize(file_path)
            max_size = 10 * 1024 * 1024  # 10MB
            
            if file_size > max_size:
                # 分块读取
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read(max_size)
                    content += "\n... [文件过大，已截断]"
            else:
                # 完整读取
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
            
            return {
                "success": True,
                "content": content,
                "file_path": file_path,
                "file_size": file_size
            }
        except Exception as e:
            return {"error": f"读取文件失败: {str(e)}"}
    
    def get_info(self) -> Dict[str, Any]:
        """获取工具信息"""
        info = super().get_info()
        info["params"] = {
            "file_path": "文件路径"
        }
        return info
