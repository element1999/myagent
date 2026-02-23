# 文件编辑工具
from typing import Dict, Any
from tools.base_tool import BaseTool
import os


class FileEditTool(BaseTool):
    """文件编辑工具"""
    
    def __init__(self):
        super().__init__()
        self.description = "编辑文件内容"
    
    def run(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """执行文件编辑
        
        Args:
            params: 包含以下参数
                file_path: 文件路径
                search_text: 要搜索的文本
                replace_text: 替换文本
                use_regex: 是否使用正则表达式 (可选，默认为False)
        
        Returns:
            包含执行结果的字典
        """
        try:
            file_path = params.get('file_path')
            if not file_path:
                return {"error": "文件路径不能为空"}
            
            if not os.path.exists(file_path):
                return {"error": f"文件不存在: {file_path}"}
            
            search_text = params.get('search_text')
            if not search_text:
                return {"error": "搜索文本不能为空"}
            
            replace_text = params.get('replace_text', '')
            use_regex = params.get('use_regex', False)
            
            # 读取文件内容
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 执行替换
            if use_regex:
                import re
                new_content = re.sub(search_text, replace_text, content)
            else:
                new_content = content.replace(search_text, replace_text)
            
            # 写入修改后的内容
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(new_content)
            
            return {
                "success": True,
                "message": f"文件编辑成功: {file_path}",
                "file_path": file_path,
                "changes_made": content != new_content,
                "original_length": len(content),
                "new_length": len(new_content)
            }
        except Exception as e:
            return {"error": f"文件编辑失败: {str(e)}"}
    
    def get_info(self) -> Dict[str, Any]:
        """获取工具信息"""
        return {
            "name": self.name,
            "description": self.description,
            "params": {
                "file_path": "文件路径",
                "search_text": "要搜索的文本",
                "replace_text": "替换文本",
                "use_regex": "是否使用正则表达式 (可选，默认为False)"
            }
        }
