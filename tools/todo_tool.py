# Todo List工具
from typing import Dict, Any, List, Optional
from tools.base_tool import BaseTool
import os
import json
import time
from datetime import datetime


class TodoTool(BaseTool):
    """Todo List工具"""
    
    def __init__(self):
        super().__init__()
        self.description = "管理任务列表"
        self.todo_file = os.path.join(os.path.dirname(__file__), "..", "todo.json")
        self.history_file = os.path.join(os.path.dirname(__file__), "..", "todo_history.json")
        
        # 确保目录存在
        os.makedirs(os.path.dirname(self.todo_file), exist_ok=True)
        os.makedirs(os.path.dirname(self.history_file), exist_ok=True)
        
        # 初始化todo文件
        self._init_todo_file()
        self._init_history_file()
    
    def _init_todo_file(self):
        """初始化todo文件"""
        if not os.path.exists(self.todo_file):
            initial_data = {
                "version": "1.0",
                "created_at": time.time(),
                "updated_at": time.time(),
                "tasks": [],
                "statistics": {
                    "total": 0,
                    "pending": 0,
                    "in_progress": 0,
                    "completed": 0
                }
            }
            with open(self.todo_file, 'w', encoding='utf-8') as f:
                json.dump(initial_data, f, ensure_ascii=False, indent=2)
    
    def _init_history_file(self):
        """初始化历史文件"""
        if not os.path.exists(self.history_file):
            initial_data = {
                "version": "1.0",
                "created_at": time.time(),
                "history": []
            }
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(initial_data, f, ensure_ascii=False, indent=2)
    
    def _load_todo(self) -> Dict[str, Any]:
        """加载todo数据"""
        with open(self.todo_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def _save_todo(self, data: Dict[str, Any]):
        """保存todo数据"""
        data["updated_at"] = time.time()
        # 更新统计信息
        data["statistics"] = self._calculate_statistics(data["tasks"])
        
        with open(self.todo_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    def _load_history(self) -> Dict[str, Any]:
        """加载历史数据"""
        with open(self.history_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def _save_history(self, data: Dict[str, Any]):
        """保存历史数据"""
        with open(self.history_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    def _calculate_statistics(self, tasks: List[Dict[str, Any]]) -> Dict[str, int]:
        """计算统计信息"""
        total = len(tasks)
        pending = sum(1 for task in tasks if task["status"] == "pending")
        in_progress = sum(1 for task in tasks if task["status"] == "in_progress")
        completed = sum(1 for task in tasks if task["status"] == "completed")
        
        return {
            "total": total,
            "pending": pending,
            "in_progress": in_progress,
            "completed": completed
        }
    
    def _add_history(self, task_id: str, action: str, details: Dict[str, Any]):
        """添加历史记录"""
        history_data = self._load_history()
        history_entry = {
            "timestamp": time.time(),
            "task_id": task_id,
            "action": action,
            "details": details
        }
        history_data["history"].append(history_entry)
        
        # 限制历史记录数量
        if len(history_data["history"]) > 1000:
            history_data["history"] = history_data["history"][-1000:]
        
        self._save_history(history_data)
    
    def run(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """执行Todo操作
        
        Args:
            params: 包含以下参数
                action: 操作类型 (required, 可选值: 'add', 'list', 'update', 'delete', 'complete', 'start', 'history')
                title: 任务标题 (add操作需要)
                description: 任务描述 (可选)
                priority: 任务优先级 (可选，默认为'medium')
                task_id: 任务ID (update, delete, complete, start操作需要)
                status: 任务状态 (update操作需要)
                depends_on: 依赖任务ID列表 (可选)
                timeout: 任务超时时间（秒）(可选)
        
        Returns:
            包含执行结果的字典
        """
        try:
            action = params.get('action')
            if not action:
                return {"error": "操作类型不能为空"}
            
            if action == 'add':
                return self._add_task(params)
            elif action == 'list':
                return self._list_tasks(params)
            elif action == 'update':
                return self._update_task(params)
            elif action == 'delete':
                return self._delete_task(params)
            elif action == 'complete':
                return self._complete_task(params)
            elif action == 'start':
                return self._start_task(params)
            elif action == 'history':
                return self._get_history(params)
            else:
                return {"error": f"不支持的操作类型: {action}"}
        except Exception as e:
            return {"error": f"Todo操作失败: {str(e)}"}
    
    def _add_task(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """添加任务"""
        title = params.get('title')
        if not title:
            return {"error": "任务标题不能为空"}
        
        description = params.get('description', '')
        priority = params.get('priority', 'medium')
        depends_on = params.get('depends_on', [])
        timeout = params.get('timeout')
        
        # 验证优先级
        if priority not in ['high', 'medium', 'low']:
            return {"error": "无效的优先级，可选值: high, medium, low"}
        
        todo_data = self._load_todo()
        
        # 生成任务ID
        task_id = f"task-{int(time.time())}-{len(todo_data['tasks'])}"
        
        # 创建任务
        task = {
            "id": task_id,
            "title": title,
            "description": description,
            "status": "pending",
            "priority": priority,
            "created_at": time.time(),
            "updated_at": time.time(),
            "completed_at": None,
            "depends_on": depends_on,
            "timeout": timeout,
            "metadata": {
                "tags": [],
                "assignee": "agent"
            }
        }
        
        # 添加任务
        todo_data['tasks'].append(task)
        self._save_todo(todo_data)
        
        # 添加历史记录
        self._add_history(task_id, "created", {
            "title": title,
            "priority": priority
        })
        
        return {
            "success": True,
            "message": "任务添加成功",
            "task": task
        }
    
    def _list_tasks(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """列出任务"""
        todo_data = self._load_todo()
        tasks = todo_data['tasks']
        
        # 过滤任务
        status = params.get('status')
        priority = params.get('priority')
        
        if status:
            tasks = [task for task in tasks if task['status'] == status]
        
        if priority:
            tasks = [task for task in tasks if task['priority'] == priority]
        
        return {
            "success": True,
            "message": "任务列表获取成功",
            "tasks": tasks,
            "statistics": todo_data['statistics']
        }
    
    def _update_task(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """更新任务"""
        task_id = params.get('task_id')
        if not task_id:
            return {"error": "任务ID不能为空"}
        
        todo_data = self._load_todo()
        task = None
        
        # 查找任务
        for t in todo_data['tasks']:
            if t['id'] == task_id:
                task = t
                break
        
        if not task:
            return {"error": f"任务不存在: {task_id}"}
        
        # 更新任务
        if 'title' in params:
            task['title'] = params['title']
        if 'description' in params:
            task['description'] = params['description']
        if 'priority' in params:
            if params['priority'] not in ['high', 'medium', 'low']:
                return {"error": "无效的优先级，可选值: high, medium, low"}
            task['priority'] = params['priority']
        if 'status' in params:
            if params['status'] not in ['pending', 'in_progress', 'completed']:
                return {"error": "无效的状态，可选值: pending, in_progress, completed"}
            task['status'] = params['status']
            if params['status'] == 'completed':
                task['completed_at'] = time.time()
        if 'depends_on' in params:
            task['depends_on'] = params['depends_on']
        if 'timeout' in params:
            task['timeout'] = params['timeout']
        
        task['updated_at'] = time.time()
        
        self._save_todo(todo_data)
        
        # 添加历史记录
        self._add_history(task_id, "updated", {
            "changes": {k: v for k, v in params.items() if k not in ['action', 'task_id']}
        })
        
        return {
            "success": True,
            "message": "任务更新成功",
            "task": task
        }
    
    def _delete_task(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """删除任务"""
        task_id = params.get('task_id')
        if not task_id:
            return {"error": "任务ID不能为空"}
        
        todo_data = self._load_todo()
        task_index = -1
        
        # 查找任务
        for i, t in enumerate(todo_data['tasks']):
            if t['id'] == task_id:
                task_index = i
                break
        
        if task_index == -1:
            return {"error": f"任务不存在: {task_id}"}
        
        # 删除任务
        task = todo_data['tasks'].pop(task_index)
        self._save_todo(todo_data)
        
        # 添加历史记录
        self._add_history(task_id, "deleted", {
            "title": task['title']
        })
        
        return {
            "success": True,
            "message": "任务删除成功",
            "task": task
        }
    
    def _complete_task(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """完成任务"""
        task_id = params.get('task_id')
        if not task_id:
            return {"error": "任务ID不能为空"}
        
        todo_data = self._load_todo()
        task = None
        
        # 查找任务
        for t in todo_data['tasks']:
            if t['id'] == task_id:
                task = t
                break
        
        if not task:
            return {"error": f"任务不存在: {task_id}"}
        
        # 更新任务状态
        task['status'] = 'completed'
        task['completed_at'] = time.time()
        task['updated_at'] = time.time()
        
        self._save_todo(todo_data)
        
        # 添加历史记录
        self._add_history(task_id, "completed", {
            "title": task['title']
        })
        
        return {
            "success": True,
            "message": "任务完成成功",
            "task": task
        }
    
    def _start_task(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """开始任务"""
        task_id = params.get('task_id')
        if not task_id:
            return {"error": "任务ID不能为空"}
        
        todo_data = self._load_todo()
        task = None
        
        # 查找任务
        for t in todo_data['tasks']:
            if t['id'] == task_id:
                task = t
                break
        
        if not task:
            return {"error": f"任务不存在: {task_id}"}
        
        # 更新任务状态
        task['status'] = 'in_progress'
        task['updated_at'] = time.time()
        
        self._save_todo(todo_data)
        
        # 添加历史记录
        self._add_history(task_id, "started", {
            "title": task['title']
        })
        
        return {
            "success": True,
            "message": "任务开始成功",
            "task": task
        }
    
    def _get_history(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """获取历史记录"""
        history_data = self._load_history()
        history = history_data['history']
        
        # 过滤历史记录
        task_id = params.get('task_id')
        if task_id:
            history = [h for h in history if h['task_id'] == task_id]
        
        # 限制返回数量
        limit = params.get('limit', 100)
        history = history[-limit:]
        
        return {
            "success": True,
            "message": "历史记录获取成功",
            "history": history,
            "total": len(history)
        }
    
    def get_info(self) -> Dict[str, Any]:
        """获取工具信息"""
        return {
            "name": self.name,
            "description": self.description,
            "params": {
                "action": "操作类型 (required, 可选值: 'add', 'list', 'update', 'delete', 'complete', 'start', 'history')",
                "title": "任务标题 (add操作需要)",
                "description": "任务描述 (可选)",
                "priority": "任务优先级 (可选，默认为'medium')",
                "task_id": "任务ID (update, delete, complete, start操作需要)",
                "status": "任务状态 (update操作需要)",
                "depends_on": "依赖任务ID列表 (可选)",
                "timeout": "任务超时时间（秒）(可选)"
            }
        }
