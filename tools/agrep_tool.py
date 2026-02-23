import os
import re
from typing import Dict, Any, List
from tools.base_tool import BaseTool

class AgrepTool(BaseTool):
    def __init__(self):
        super().__init__()
        self.description = "文本搜索工具"
        self.max_results = 1000
        self.case_sensitive = False
    
    def run(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """执行文本搜索
        
        Args:
            params: 包含以下参数
                pattern: 搜索模式
                files: 要搜索的文件列表
                use_regex: 是否使用正则表达式 (可选，默认为False)
                case_sensitive: 是否区分大小写 (可选，默认为False)
                max_results: 最大结果数 (可选，默认为1000)
        
        Returns:
            包含搜索结果的字典
        """
        try:
            pattern = params.get("pattern")
            if not pattern:
                return {"error": "搜索模式不能为空"}
            
            files = params.get("files", [])
            if not files:
                return {"error": "文件列表不能为空"}
            
            use_regex = params.get("use_regex", False)
            case_sensitive = params.get("case_sensitive", self.case_sensitive)
            max_results = params.get("max_results", self.max_results)
            
            results = []
            for file_path in files:
                if not os.path.exists(file_path):
                    continue
                
                if os.path.isdir(file_path):
                    continue
                
                try:
                    with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
                        for line_num, line in enumerate(f, 1):
                            if self._match_pattern(line, pattern, use_regex, case_sensitive):
                                results.append({
                                    "file_path": file_path,
                                    "line_number": line_num,
                                    "content": line.strip()
                                })
                                if len(results) >= max_results:
                                    break
                except Exception as e:
                    continue
            
            return {
                "success": True,
                "message": "文本搜索成功",
                "pattern": pattern,
                "files": files,
                "results": results,
                "total_results": len(results)
            }
        except Exception as e:
            return {"error": f"文本搜索失败: {str(e)}"}
    
    def _match_pattern(self, line: str, pattern: str, use_regex: bool, case_sensitive: bool) -> bool:
        """匹配模式"""
        if use_regex:
            flags = 0 if case_sensitive else re.IGNORECASE
            return bool(re.search(pattern, line, flags))
        else:
            if not case_sensitive:
                line = line.lower()
                pattern = pattern.lower()
            return pattern in line
    
    def get_info(self) -> Dict[str, Any]:
        """获取工具信息"""
        return {
            "name": self.name,
            "description": self.description,
            "params": {
                "pattern": "搜索模式",
                "files": "要搜索的文件列表",
                "use_regex": "是否使用正则表达式 (可选，默认为False)",
                "case_sensitive": "是否区分大小写 (可选，默认为False)",
                "max_results": "最大结果数 (可选，默认为1000)"
            }
        }
