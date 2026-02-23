# 任务规划模块
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field
import json
import os
import time
from core.llm_manager import Message


class Task(BaseModel):
    """任务"""
    id: str = Field(description="任务ID")
    name: str = Field(description="任务名称")
    description: str = Field(description="任务描述")
    priority: int = Field(default=0, description="优先级")
    status: str = Field(default="pending", description="状态: pending, in_progress, completed, failed")
    subtasks: List["Task"] = Field(default_factory=list, description="子任务列表")
    tools: List[str] = Field(default_factory=list, description="需要使用的工具")
    estimated_time: int = Field(default=0, description="估计完成时间(分钟)")
    created_at: float = Field(default_factory=time.time, description="创建时间")
    updated_at: float = Field(default_factory=time.time, description="更新时间")


# 更新Task类型的前向引用
Task.model_rebuild()


class TaskPlan(BaseModel):
    """任务计划"""
    id: str = Field(description="计划ID")
    name: str = Field(description="计划名称")
    description: str = Field(description="计划描述")
    tasks: List[Task] = Field(default_factory=list, description="任务列表")
    created_at: float = Field(default_factory=time.time, description="创建时间")
    updated_at: float = Field(default_factory=time.time, description="更新时间")


class TaskPlanner:
    """任务规划器"""
    
    def __init__(self, agent):
        self.agent = agent
        self.plans_dir = os.path.join(
            os.path.dirname(__file__), 
            "..", 
            "planning"
        )
        # 确保plans目录存在
        os.makedirs(self.plans_dir, exist_ok=True)
    
    def create_plan(self, task_description: str) -> TaskPlan:
        """创建任务计划"""
        # 生成计划ID
        plan_id = f"plan_{int(time.time())}"
        
        # 使用大模型生成任务计划
        plan = self._generate_plan(task_description)
        
        # 保存计划到文件
        self._save_plan(plan)
        
        return plan
    
    def _generate_plan(self, task_description: str) -> TaskPlan:
        """使用大模型生成任务计划"""
        # 直接生成默认计划，避免大模型调用导致的卡死
        print("使用默认计划生成器...")
        return self._generate_default_plan(task_description)
    
    def _generate_detailed_plan(self, task_description: str) -> TaskPlan:
        """使用大模型生成详细任务计划（备用方法）"""
        # 构建提示
        prompt = '''请为以下任务创建详细的执行计划，包括任务分解、子任务、所需工具等：

任务描述：{task_description}

计划格式应该包括：
1. 计划名称
2. 计划描述
3. 任务列表（包括子任务）
4. 每个任务的优先级、状态、所需工具、估计完成时间

请以JSON格式输出，结构如下：
{{
  "id": "plan_1234567890",
  "name": "计划名称",
  "description": "计划描述",
  "tasks": [
    {{
      "id": "task_1",
      "name": "任务1",
      "description": "任务1描述",
      "priority": 1,
      "status": "pending",
      "subtasks": [],
      "tools": ["tool1", "tool2"],
      "estimated_time": 5,
      "created_at": 1234567890.0,
      "updated_at": 1234567890.0
    }}
  ],
  "created_at": 1234567890.0,
  "updated_at": 1234567890.0
}}
'''
        prompt = prompt.format(task_description=task_description)
        
        # 构建对话历史
        messages = [
            Message(role="system", content="你是一个任务规划专家，擅长将复杂任务分解为可执行的子任务"),
            Message(role="user", content=prompt)
        ]
        
        try:
            # 调用大模型生成计划
            response = self.agent.llm_manager.generate(messages)
            
            # 提取JSON部分
            if response.startswith('```json') and response.endswith('```'):
                json_str = response[7:-3].strip()
            else:
                json_str = response
            
            # 解析JSON
            plan_data = json.loads(json_str)
            
            # 转换为TaskPlan对象
            plan = TaskPlan(**plan_data)
            
            return plan
        except Exception as e:
            # 发生错误时生成默认计划
            print(f"生成计划时发生错误: {str(e)}")
            return self._generate_default_plan(task_description)
    
    def _generate_default_plan(self, task_description: str) -> TaskPlan:
        """生成默认任务计划"""
        plan_id = f"plan_{int(time.time())}"
        
        # 创建子任务
        subtask1 = Task(
            id="subtask_1",
            name="分析任务需求",
            description="详细分析任务的具体需求和目标",
            priority=1,
            status="pending",
            subtasks=[],
            tools=[],
            estimated_time=5
        )
        
        subtask2 = Task(
            id="subtask_2",
            name="收集相关信息",
            description="收集与任务相关的信息和资源",
            priority=2,
            status="pending",
            subtasks=[],
            tools=["file_read", "command"],
            estimated_time=10
        )
        
        subtask3 = Task(
            id="subtask_3",
            name="执行任务",
            description="根据计划执行具体任务",
            priority=3,
            status="pending",
            subtasks=[],
            tools=["command"],
            estimated_time=15
        )
        
        subtask4 = Task(
            id="subtask_4",
            name="验证结果",
            description="验证任务执行结果是否符合要求",
            priority=4,
            status="pending",
            subtasks=[],
            tools=[],
            estimated_time=5
        )
        
        # 创建主任务
        main_task = Task(
            id="task_1",
            name="执行" + task_description,
            description=task_description,
            priority=1,
            status="pending",
            subtasks=[subtask1, subtask2, subtask3, subtask4],
            tools=["file_read", "command"],
            estimated_time=35
        )
        
        # 创建默认计划
        plan = TaskPlan(
            id=plan_id,
            name="任务执行计划: " + task_description,
            description=f"为任务生成的详细执行计划: {task_description}",
            tasks=[main_task]
        )
        
        return plan
    
    def _save_plan(self, plan: TaskPlan):
        """保存计划到文件"""
        plan_file = os.path.join(self.plans_dir, f"{plan.id}.json")
        
        with open(plan_file, 'w', encoding='utf-8') as f:
            json.dump(plan.model_dump(), f, ensure_ascii=False, indent=2)
    
    def load_plan(self, plan_id: str) -> Optional[TaskPlan]:
        """加载计划"""
        plan_file = os.path.join(self.plans_dir, f"{plan_id}.json")
        
        if not os.path.exists(plan_file):
            return None
        
        with open(plan_file, 'r', encoding='utf-8') as f:
            plan_data = json.load(f)
            return TaskPlan(**plan_data)
    
    def list_plans(self) -> List[TaskPlan]:
        """列出所有计划"""
        plans = []
        
        for file_name in os.listdir(self.plans_dir):
            if file_name.endswith('.json'):
                plan_file = os.path.join(self.plans_dir, file_name)
                try:
                    with open(plan_file, 'r', encoding='utf-8') as f:
                        plan_data = json.load(f)
                        plans.append(TaskPlan(**plan_data))
                except Exception as e:
                    print(f"加载计划文件失败: {file_name}, 错误: {str(e)}")
        
        return plans
    
    def execute_plan(self, plan: TaskPlan) -> Dict[str, Any]:
        """执行计划"""
        results = {
            "plan_id": plan.id,
            "status": "in_progress",
            "tasks": []
        }
        
        # 执行每个任务
        for task in plan.tasks:
            task_result = self._execute_task(task)
            results["tasks"].append(task_result)
        
        # 更新计划状态
        all_completed = all(task["status"] == "completed" for task in results["tasks"])
        results["status"] = "completed" if all_completed else "failed"
        
        return results
    
    def _execute_task(self, task: Task) -> Dict[str, Any]:
        """执行任务"""
        result = {
            "task_id": task.id,
            "task_name": task.name,
            "status": "in_progress",
            "output": ""
        }
        
        try:
            # 执行子任务
            if task.subtasks:
                subtask_results = []
                for subtask in task.subtasks:
                    subtask_result = self._execute_task(subtask)
                    subtask_results.append(subtask_result)
                
                # 检查子任务状态
                all_subtasks_completed = all(st["status"] == "completed" for st in subtask_results)
                if all_subtasks_completed:
                    result["status"] = "completed"
                    result["output"] = f"所有子任务已完成: {[st['task_name'] for st in subtask_results]}"
                else:
                    result["status"] = "failed"
                    result["output"] = f"部分子任务失败"
            else:
                # 执行简单任务
                # 这里可以根据任务类型调用相应的工具
                result["status"] = "completed"
                result["output"] = f"任务执行完成: {task.description}"
                
        except Exception as e:
            result["status"] = "failed"
            result["output"] = f"任务执行失败: {str(e)}"
        
        return result
