# 文件写入工具
from typing import Dict, Any
from tools.base_tool import BaseTool
import os


class FileWriteTool(BaseTool):
    """文件写入工具"""
    
    def __init__(self):
        super().__init__()
        self.description = "写入文件内容"
    
    def run(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """执行文件写入
        
        Args:
            params: 包含以下参数
                file_path: 文件路径
                content: 文件内容
                mode: 写入模式 (可选，默认为'w'，可设置为'a'追加)
        
        Returns:
            包含执行结果的字典
        """
        try:
            file_path = params.get('file_path')
            if not file_path:
                return {"error": "文件路径不能为空"}
            
            content = params.get('content', '')
            mode = params.get('mode', 'w')
            
            # 确保目录存在
            directory = os.path.dirname(file_path)
            if directory and not os.path.exists(directory):
                os.makedirs(directory, exist_ok=True)
            
            # 写入文件
            with open(file_path, mode, encoding='utf-8') as f:
                f.write(content)
            
            return {
                "success": True,
                "message": f"文件写入成功: {file_path}",
                "file_path": file_path,
                "mode": mode,
                "content_length": len(content)
            }
        except Exception as e:
            return {"error": f"文件写入失败: {str(e)}"}
    
    def get_info(self) -> Dict[str, Any]:
        """获取工具信息"""
        return {
            "name": self.name,
            "description": self.description,
            "params": {
                "file_path": "文件路径",
                "content": "文件内容",
                "mode": "写入模式 (可选，默认为'w'，可设置为'a'追加)"
            }
        }
