# MCP协议工具
from typing import Dict, Any, List
from tools.base_tool import BaseTool
import os
import json
import time
import threading
import socket
from http.server import HTTPServer, BaseHTTPRequestHandler


class MCPHandler(BaseHTTPRequestHandler):
    """MCP HTTP请求处理器"""
    
    def do_POST(self):
        """处理POST请求"""
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length)
        
        try:
            # 解析请求数据
            request_data = json.loads(post_data.decode('utf-8'))
            
            # 处理MCP请求
            response_data = self.server.mcp_service.handle_request(request_data)
            
            # 发送响应
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(response_data).encode('utf-8'))
        except Exception as e:
            # 发送错误响应
            self.send_response(500)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            error_response = {
                "error": str(e),
                "code": 500
            }
            self.wfile.write(json.dumps(error_response).encode('utf-8'))
    
    def log_message(self, format, *args):
        """覆盖日志方法，减少输出"""
        pass


class MCPServer(HTTPServer):
    """MCP服务器"""
    
    def __init__(self, server_address, RequestHandlerClass, mcp_service):
        super().__init__(server_address, RequestHandlerClass)
        self.mcp_service = mcp_service


class MCPService:
    """MCP服务"""
    
    def __init__(self, host='localhost', port=8080):
        self.host = host
        self.port = port
        self.server = None
        self.server_thread = None
        self.running = False
        self.context = {}
    
    def start(self):
        """启动MCP服务器"""
        if self.running:
            return True
        
        try:
            # 创建服务器实例
            self.server = MCPServer((self.host, self.port), MCPHandler, self)
            self.running = True
            
            # 在后台线程中启动服务器
            self.server_thread = threading.Thread(target=self._run_server, daemon=True)
            self.server_thread.start()
            
            return True
        except Exception as e:
            print(f"启动MCP服务器失败: {e}")
            self.running = False
            return False
    
    def stop(self):
        """停止MCP服务器"""
        if not self.running:
            return True
        
        try:
            self.running = False
            if self.server:
                self.server.shutdown()
                self.server.server_close()
            if self.server_thread:
                self.server_thread.join(timeout=5)
            return True
        except Exception as e:
            print(f"停止MCP服务器失败: {e}")
            return False
    
    def _run_server(self):
        """运行服务器"""
        if self.server:
            try:
                self.server.serve_forever()
            except Exception as e:
                if self.running:
                    print(f"MCP服务器运行失败: {e}")
    
    def handle_request(self, request_data: Dict[str, Any]) -> Dict[str, Any]:
        """处理MCP请求"""
        try:
            action = request_data.get('action')
            
            if action == 'get_context':
                return self._get_context(request_data)
            elif action == 'set_context':
                return self._set_context(request_data)
            elif action == 'clear_context':
                return self._clear_context(request_data)
            elif action == 'ping':
                return {
                    "status": "ok",
                    "timestamp": time.time()
                }
            else:
                return {
                    "error": f"不支持的操作: {action}",
                    "code": 400
                }
        except Exception as e:
            return {
                "error": str(e),
                "code": 500
            }
    
    def _get_context(self, request_data: Dict[str, Any]) -> Dict[str, Any]:
        """获取上下文"""
        context_id = request_data.get('context_id')
        if context_id:
            context = self.context.get(context_id, {})
            return {
                "status": "ok",
                "context": context
            }
        else:
            return {
                "error": "缺少context_id",
                "code": 400
            }
    
    def _set_context(self, request_data: Dict[str, Any]) -> Dict[str, Any]:
        """设置上下文"""
        context_id = request_data.get('context_id')
        context_data = request_data.get('context', {})
        
        if context_id:
            self.context[context_id] = context_data
            return {
                "status": "ok",
                "message": "上下文设置成功"
            }
        else:
            return {
                "error": "缺少context_id",
                "code": 400
            }
    
    def _clear_context(self, request_data: Dict[str, Any]) -> Dict[str, Any]:
        """清除上下文"""
        context_id = request_data.get('context_id')
        
        if context_id:
            if context_id in self.context:
                del self.context[context_id]
            return {
                "status": "ok",
                "message": "上下文清除成功"
            }
        else:
            return {
                "error": "缺少context_id",
                "code": 400
            }
    
    def is_running(self) -> bool:
        """检查服务器是否运行"""
        return self.running
    
    def get_address(self) -> str:
        """获取服务器地址"""
        return f"http://{self.host}:{self.port}"


class MCPTool(BaseTool):
    """MCP协议工具"""
    
    def __init__(self):
        super().__init__()
        self.description = "MCP协议工具"
        self.mcp_service = None
    
    def run(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """执行MCP操作
        
        Args:
            params: 包含以下参数
                action: 操作类型 (required, 可选值: 'start', 'stop', 'status', 'get_context', 'set_context', 'clear_context')
                host: 服务器主机 (可选，默认为'localhost')
                port: 服务器端口 (可选，默认为8080)
                context_id: 上下文ID (get_context, set_context, clear_context操作需要)
                context: 上下文数据 (set_context操作需要)
        
        Returns:
            包含执行结果的字典
        """
        try:
            action = params.get('action')
            if not action:
                return {"error": "操作类型不能为空"}
            
            host = params.get('host', 'localhost')
            port = params.get('port', 8080)
            
            if action == 'start':
                return self._start_service(host, port)
            elif action == 'stop':
                return self._stop_service()
            elif action == 'status':
                return self._get_status()
            elif action == 'get_context':
                return self._get_context(params)
            elif action == 'set_context':
                return self._set_context(params)
            elif action == 'clear_context':
                return self._clear_context(params)
            else:
                return {"error": f"不支持的操作类型: {action}"}
        except Exception as e:
            return {"error": f"MCP操作失败: {str(e)}"}
    
    def _start_service(self, host: str, port: int) -> Dict[str, Any]:
        """启动MCP服务"""
        if self.mcp_service and self.mcp_service.is_running():
            return {
                "success": True,
                "message": "MCP服务已运行",
                "address": self.mcp_service.get_address()
            }
        
        self.mcp_service = MCPService(host, port)
        success = self.mcp_service.start()
        
        if success:
            return {
                "success": True,
                "message": "MCP服务启动成功",
                "address": self.mcp_service.get_address()
            }
        else:
            return {
                "error": "MCP服务启动失败"
            }
    
    def _stop_service(self) -> Dict[str, Any]:
        """停止MCP服务"""
        if not self.mcp_service:
            return {
                "success": True,
                "message": "MCP服务未运行"
            }
        
        success = self.mcp_service.stop()
        
        if success:
            return {
                "success": True,
                "message": "MCP服务停止成功"
            }
        else:
            return {
                "error": "MCP服务停止失败"
            }
    
    def _get_status(self) -> Dict[str, Any]:
        """获取服务状态"""
        if self.mcp_service and self.mcp_service.is_running():
            return {
                "success": True,
                "message": "MCP服务运行中",
                "status": "running",
                "address": self.mcp_service.get_address()
            }
        else:
            return {
                "success": True,
                "message": "MCP服务未运行",
                "status": "stopped"
            }
    
    def _get_context(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """获取上下文"""
        if not self.mcp_service or not self.mcp_service.is_running():
            return {"error": "MCP服务未运行"}
        
        context_id = params.get('context_id')
        if not context_id:
            return {"error": "上下文ID不能为空"}
        
        request_data = {
            'action': 'get_context',
            'context_id': context_id
        }
        return self.mcp_service.handle_request(request_data)
    
    def _set_context(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """设置上下文"""
        if not self.mcp_service or not self.mcp_service.is_running():
            return {"error": "MCP服务未运行"}
        
        context_id = params.get('context_id')
        if not context_id:
            return {"error": "上下文ID不能为空"}
        
        context = params.get('context', {})
        
        request_data = {
            'action': 'set_context',
            'context_id': context_id,
            'context': context
        }
        return self.mcp_service.handle_request(request_data)
    
    def _clear_context(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """清除上下文"""
        if not self.mcp_service or not self.mcp_service.is_running():
            return {"error": "MCP服务未运行"}
        
        context_id = params.get('context_id')
        if not context_id:
            return {"error": "上下文ID不能为空"}
        
        request_data = {
            'action': 'clear_context',
            'context_id': context_id
        }
        return self.mcp_service.handle_request(request_data)
    
    def get_info(self) -> Dict[str, Any]:
        """获取工具信息"""
        return {
            "name": self.name,
            "description": self.description,
            "params": {
                "action": "操作类型 (required, 可选值: 'start', 'stop', 'status', 'get_context', 'set_context', 'clear_context')",
                "host": "服务器主机 (可选，默认为'localhost')",
                "port": "服务器端口 (可选，默认为8080)",
                "context_id": "上下文ID (get_context, set_context, clear_context操作需要)",
                "context": "上下文数据 (set_context操作需要)"
            }
        }
