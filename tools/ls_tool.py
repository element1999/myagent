# LS工具 - 查看目录结构
from tools.base_tool import BaseTool
from typing import Dict, Any
import os


class LSTool(BaseTool):
    """LS工具 - 查看目录结构"""
    
    def __init__(self):
        super().__init__()
        self.name = "ls"
        self.description = "查看目录结构，支持查看指定路径的文件和子目录"
    
    def run(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """执行LS命令
        
        Args:
            params: 命令参数，包含path和ignore等
            - path: 目录路径，默认为当前目录
            - ignore: 要忽略的文件或目录列表
            
        Returns:
            目录结构信息
        """
        try:
            # 获取路径参数，默认为当前目录
            path = params.get('path', '.')
            ignore = params.get('ignore', [])
            
            # 检查路径是否存在
            if not os.path.exists(path):
                return {"error": f"路径不存在: {path}"}
            
            # 检查路径是否是目录
            if not os.path.isdir(path):
                return {"error": f"路径不是目录: {path}"}
            
            # 获取目录内容
            entries = os.listdir(path)
            
            # 过滤忽略的文件或目录
            if ignore:
                entries = [entry for entry in entries if entry not in ignore]
            
            # 分类文件和目录
            files = []
            directories = []
            
            for entry in entries:
                entry_path = os.path.join(path, entry)
                if os.path.isdir(entry_path):
                    directories.append(entry)
                else:
                    files.append(entry)
            
            # 构建目录结构信息
            result = {
                "success": True,
                "path": path,
                "directories": directories,
                "files": files,
                "total_directories": len(directories),
                "total_files": len(files),
                "total_entries": len(entries)
            }
            
            return result
        except Exception as e:
            return {"error": f"执行LS命令失败: {str(e)}"}
    
    def get_info(self) -> Dict[str, Any]:
        """获取工具信息"""
        info = super().get_info()
        info["params"] = {
            "path": "目录路径，默认为当前目录",
            "ignore": "要忽略的文件或目录列表"
        }
        return info
