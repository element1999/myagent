# 文件删除工具
from typing import Dict, Any
from tools.base_tool import BaseTool
import os
import shutil


class FileDeleteTool(BaseTool):
    """文件删除工具"""
    
    def __init__(self):
        super().__init__()
        self.description = "删除文件或目录"
    
    def run(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """执行文件删除
        
        Args:
            params: 包含以下参数
                file_path: 文件或目录路径
                recursive: 是否递归删除目录 (可选，默认为False)
        
        Returns:
            包含执行结果的字典
        """
        try:
            file_path = params.get('file_path')
            if not file_path:
                return {"error": "文件路径不能为空"}
            
            if not os.path.exists(file_path):
                return {"error": f"文件或目录不存在: {file_path}"}
            
            recursive = params.get('recursive', False)
            
            # 检查是否为目录
            if os.path.isdir(file_path):
                if not recursive:
                    return {"error": f"{file_path} 是目录，请设置 recursive=True 以递归删除"}
                
                # 删除目录
                shutil.rmtree(file_path)
                return {
                    "success": True,
                    "message": f"目录删除成功: {file_path}",
                    "file_path": file_path,
                    "is_directory": True,
                    "recursive": True
                }
            else:
                # 删除文件
                os.remove(file_path)
                return {
                    "success": True,
                    "message": f"文件删除成功: {file_path}",
                    "file_path": file_path,
                    "is_directory": False
                }
        except Exception as e:
            return {"error": f"文件删除失败: {str(e)}"}
    
    def get_info(self) -> Dict[str, Any]:
        """获取工具信息"""
        return {
            "name": self.name,
            "description": self.description,
            "params": {
                "file_path": "文件或目录路径",
                "recursive": "是否递归删除目录 (可选，默认为False)"
            }
        }
