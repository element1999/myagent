import glob
import os
from typing import Dict, Any, List
from tools.base_tool import BaseTool

class GlobTool(BaseTool):
    def __init__(self):
        super().__init__()
        self.description = "文件模式匹配工具"
        self.max_results = 1000
    
    def run(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """执行文件模式匹配
        
        Args:
            params: 包含以下参数
                pattern: 文件匹配模式，例如 *.py
                recursive: 是否递归搜索 (可选，默认为False)
                max_results: 最大结果数 (可选，默认为1000)
                include_dirs: 是否包含目录 (可选，默认为True)
                include_files: 是否包含文件 (可选，默认为True)
        
        Returns:
            包含匹配结果的字典
        """
        try:
            pattern = params.get("pattern")
            if not pattern:
                return {"error": "文件匹配模式不能为空"}
            
            recursive = params.get("recursive", False)
            max_results = params.get("max_results", self.max_results)
            include_dirs = params.get("include_dirs", True)
            include_files = params.get("include_files", True)
            
            # 执行glob搜索
            results = glob.glob(pattern, recursive=recursive)
            
            # 过滤结果
            filtered_results = []
            for result in results:
                if os.path.isdir(result):
                    if include_dirs:
                        filtered_results.append({
                            "path": os.path.abspath(result),
                            "type": "directory"
                        })
                else:
                    if include_files:
                        filtered_results.append({
                            "path": os.path.abspath(result),
                            "type": "file"
                        })
                
                if len(filtered_results) >= max_results:
                    break
            
            return {
                "success": True,
                "message": "文件模式匹配成功",
                "pattern": pattern,
                "recursive": recursive,
                "results": filtered_results,
                "total_results": len(filtered_results)
            }
        except Exception as e:
            return {"error": f"文件模式匹配失败: {str(e)}"}
    
    def get_info(self) -> Dict[str, Any]:
        """获取工具信息"""
        return {
            "name": self.name,
            "description": self.description,
            "params": {
                "pattern": "文件匹配模式，例如 *.py",
                "recursive": "是否递归搜索 (可选，默认为False)",
                "max_results": "最大结果数 (可选，默认为1000)",
                "include_dirs": "是否包含目录 (可选，默认为True)",
                "include_files": "是否包含文件 (可选，默认为True)"
            }
        }
