# AST文件搜索工具
from typing import Dict, Any, List, Optional
from tools.base_tool import BaseTool
import os
import ast
import re


class ASTSearchTool(BaseTool):
    """AST文件搜索工具"""
    
    def __init__(self):
        super().__init__()
        self.description = "AST文件搜索"
    
    def run(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """执行AST搜索
        
        Args:
            params: 包含以下参数
                query: 搜索查询
                file_pattern: 文件模式 (可选，默认为'*.py')
                search_type: 搜索类型 (可选，默认为'function'，可设置为'class', 'variable', 'import', 'call')
                include_content: 是否包含内容 (可选，默认为True)
        
        Returns:
            包含搜索结果的字典
        """
        try:
            query = params.get('query')
            if not query:
                return {"error": "搜索查询不能为空"}
            
            file_pattern = params.get('file_pattern', '*.py')
            search_type = params.get('search_type', 'function')
            include_content = params.get('include_content', True)
            
            # 收集文件
            files = self._glob_files(file_pattern)
            if not files:
                return {"error": f"没有找到匹配的文件: {file_pattern}"}
            
            # 执行搜索
            results = []
            for file_path in files:
                file_results = self._search_file(file_path, query, search_type, include_content)
                results.extend(file_results)
            
            return {
                "success": True,
                "message": "AST搜索成功",
                "query": query,
                "file_pattern": file_pattern,
                "search_type": search_type,
                "results": results,
                "total_results": len(results)
            }
        except Exception as e:
            return {"error": f"AST搜索失败: {str(e)}"}
    
    def _glob_files(self, pattern: str) -> List[str]:
        """根据模式收集文件"""
        import glob
        return glob.glob(pattern, recursive=True)
    
    def _search_file(self, file_path: str, query: str, search_type: str, include_content: bool) -> List[Dict[str, Any]]:
        """搜索单个文件"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            tree = ast.parse(content)
            results = []
            
            # 搜索函数
            if search_type == 'function':
                for node in ast.walk(tree):
                    if isinstance(node, ast.FunctionDef):
                        if self._match_query(node.name, query):
                            results.append(self._create_function_result(file_path, node, content, include_content))
            
            # 搜索类
            elif search_type == 'class':
                for node in ast.walk(tree):
                    if isinstance(node, ast.ClassDef):
                        if self._match_query(node.name, query):
                            results.append(self._create_class_result(file_path, node, content, include_content))
            
            # 搜索变量
            elif search_type == 'variable':
                for node in ast.walk(tree):
                    if isinstance(node, ast.Assign):
                        for target in node.targets:
                            if isinstance(target, ast.Name):
                                if self._match_query(target.id, query):
                                    results.append(self._create_variable_result(file_path, node, target.id, content, include_content))
            
            # 搜索导入
            elif search_type == 'import':
                for node in ast.walk(tree):
                    if isinstance(node, ast.Import):
                        for alias in node.names:
                            if self._match_query(alias.name, query):
                                results.append(self._create_import_result(file_path, node, alias, content, include_content))
                    elif isinstance(node, ast.ImportFrom):
                        if self._match_query(node.module, query) if node.module else False:
                            results.append(self._create_import_from_result(file_path, node, content, include_content))
            
            # 搜索调用
            elif search_type == 'call':
                for node in ast.walk(tree):
                    if isinstance(node, ast.Call):
                        if isinstance(node.func, ast.Name):
                            if self._match_query(node.func.id, query):
                                results.append(self._create_call_result(file_path, node, node.func.id, content, include_content))
                        elif isinstance(node.func, ast.Attribute):
                            if self._match_query(node.func.attr, query):
                                results.append(self._create_call_result(file_path, node, f"{node.func.value.id}.{node.func.attr}", content, include_content))
            
            return results
        except Exception as e:
            print(f"搜索文件失败 {file_path}: {e}")
            return []
    
    def _match_query(self, name: str, query: str) -> bool:
        """匹配查询"""
        try:
            # 尝试正则表达式匹配
            return bool(re.search(query, name))
        except:
            # 否则进行简单字符串匹配
            return query in name
    
    def _create_function_result(self, file_path: str, node: ast.FunctionDef, content: str, include_content: bool) -> Dict[str, Any]:
        """创建函数结果"""
        result = {
            "file_path": file_path,
            "line_number": node.lineno,
            "type": "function",
            "name": node.name,
            "signature": self._get_function_signature(node)
        }
        
        if include_content:
            result["content"] = self._get_node_content(content, node)
        
        return result
    
    def _create_class_result(self, file_path: str, node: ast.ClassDef, content: str, include_content: bool) -> Dict[str, Any]:
        """创建类结果"""
        result = {
            "file_path": file_path,
            "line_number": node.lineno,
            "type": "class",
            "name": node.name,
            "bases": [base.id if isinstance(base, ast.Name) else str(base) for base in node.bases]
        }
        
        if include_content:
            result["content"] = self._get_node_content(content, node)
        
        return result
    
    def _create_variable_result(self, file_path: str, node: ast.Assign, name: str, content: str, include_content: bool) -> Dict[str, Any]:
        """创建变量结果"""
        result = {
            "file_path": file_path,
            "line_number": node.lineno,
            "type": "variable",
            "name": name
        }
        
        if include_content:
            result["content"] = self._get_node_content(content, node)
        
        return result
    
    def _create_import_result(self, file_path: str, node: ast.Import, alias: ast.alias, content: str, include_content: bool) -> Dict[str, Any]:
        """创建导入结果"""
        result = {
            "file_path": file_path,
            "line_number": node.lineno,
            "type": "import",
            "name": alias.name,
            "asname": alias.asname
        }
        
        if include_content:
            result["content"] = self._get_node_content(content, node)
        
        return result
    
    def _create_import_from_result(self, file_path: str, node: ast.ImportFrom, content: str, include_content: bool) -> Dict[str, Any]:
        """创建从...导入结果"""
        result = {
            "file_path": file_path,
            "line_number": node.lineno,
            "type": "import_from",
            "module": node.module,
            "names": [alias.name for alias in node.names]
        }
        
        if include_content:
            result["content"] = self._get_node_content(content, node)
        
        return result
    
    def _create_call_result(self, file_path: str, node: ast.Call, name: str, content: str, include_content: bool) -> Dict[str, Any]:
        """创建调用结果"""
        result = {
            "file_path": file_path,
            "line_number": node.lineno,
            "type": "call",
            "name": name,
            "args_count": len(node.args),
            "keywords_count": len(node.keywords)
        }
        
        if include_content:
            result["content"] = self._get_node_content(content, node)
        
        return result
    
    def _get_function_signature(self, node: ast.FunctionDef) -> str:
        """获取函数签名"""
        args = []
        
        # 添加位置参数
        for arg in node.args.args:
            args.append(arg.arg)
        
        # 添加可变位置参数
        if node.args.vararg:
            args.append(f"*{node.args.vararg.arg}")
        
        # 添加关键字参数
        if node.args.kwonlyargs:
            args.append("*")
            for arg in node.args.kwonlyargs:
                args.append(arg.arg)
        
        # 添加可变关键字参数
        if node.args.kwarg:
            args.append(f"**{node.args.kwarg.arg}")
        
        return f"def {node.name}({', '.join(args)}):"
    
    def _get_node_content(self, content: str, node: ast.AST) -> str:
        """获取节点内容"""
        try:
            lines = content.split('\n')
            start_line = node.lineno - 1
            if hasattr(node, 'end_lineno'):
                end_line = node.end_lineno
            else:
                # 简单处理，获取当前行
                end_line = node.lineno
            
            return '\n'.join(lines[start_line:end_line])
        except:
            return ""
    
    def get_info(self) -> Dict[str, Any]:
        """获取工具信息"""
        return {
            "name": self.name,
            "description": self.description,
            "params": {
                "query": "搜索查询",
                "file_pattern": "文件模式 (可选，默认为'*.py')",
                "search_type": "搜索类型 (可选，默认为'function'，可设置为'class', 'variable', 'import', 'call')",
                "include_content": "是否包含内容 (可选，默认为True)"
            }
        }
