import requests
import json
import time
from typing import Dict, Any, Optional, List
from pydantic import BaseModel, Field


class LLMConfig(BaseModel):
    """LLM配置"""
    api_key: str
    base_url: str
    model_name: str
    timeout: int = Field(default=60, description="请求超时时间（秒）")
    max_retries: int = Field(default=3, description="最大重试次数")


class Message(BaseModel):
    """对话消息"""
    role: str = Field(description="角色：user, assistant, system, tool")
    content: str = Field(description="消息内容")
    tool_call_id: Optional[str] = Field(default=None, description="工具调用ID")


class ToolParam(BaseModel):
    """工具参数"""
    type: str = Field(default="object", description="参数类型")
    properties: Dict[str, Any] = Field(default_factory=dict, description="参数属性")
    required: List[str] = Field(default_factory=list, description="必填参数")


class Tool(BaseModel):
    """工具定义"""
    type: str = Field(default="function", description="工具类型")
    function: Dict[str, Any] = Field(description="函数定义")


class ToolCall(BaseModel):
    """工具调用"""
    thought: Optional[str] = Field(default=None, description="思考过程")
    name: str = Field(description="工具名称")
    params: Dict[str, Any] = Field(description="工具参数")


class LLMResponse(BaseModel):
    """LLM响应"""
    content: str = Field(description="响应内容")
    tool_calls: Optional[List[Dict[str, Any]]] = Field(default=None, description="工具调用")


class LLMManager:
    def __init__(self, config: LLMConfig):
        self.config = config
        self.api_key = config.api_key
        self.base_url = config.base_url
        self.model_name = config.model_name
        self.timeout = config.timeout
        self.max_retries = config.max_retries
    
    def generate(self, messages: List[Message], temperature: float = 0.7, max_tokens: int = 1000) -> str:
        """生成文本"""
        retries = 0
        while retries < self.max_retries:
            try:
                response = self._call_api(messages, temperature, max_tokens)
                return response
            except Exception as e:
                retries += 1
                if retries >= self.max_retries:
                    raise
                # 指数退避
                sleep_time = 2 ** (retries - 1)
                time.sleep(sleep_time)
    
    def _call_api(self, messages: List[Message], temperature: float, max_tokens: int) -> str:
        """调用API"""
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
        
        # 转换Message对象为字典
        messages_dict = [msg.model_dump() for msg in messages]
        
        payload = {
            "model": self.model_name,
            "messages": messages_dict,
            "temperature": temperature,
            "max_tokens": max_tokens
        }
        
        try:
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=payload,
                timeout=self.timeout
            )
            
            response.raise_for_status()
            data = response.json()
            
            return data["choices"][0]["message"]["content"]
        except Exception as e:
            # 发生错误时返回错误信息
            raise Exception(f"大模型API调用失败: {str(e)}")
    
    def generate_with_tools(self, messages: List[Message], tools: List[Tool], temperature: float = 0.7) -> Dict[str, Any]:
        """使用工具调用能力"""
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
        
        # 转换Message对象为字典
        messages_dict = [msg.model_dump() for msg in messages]
        
        # 转换Tool对象为字典
        tools_dict = [tool.model_dump() for tool in tools]
        
        payload = {
            "model": self.model_name,
            "messages": messages_dict,
            "tools": tools_dict,
            "tool_choice": "auto",
            "temperature": temperature
        }
        
        response = requests.post(
            f"{self.base_url}/chat/completions",
            headers=headers,
            json=payload,
            timeout=self.timeout
        )
        
        response.raise_for_status()
        return response.json()
    
    def handle_tool_response(self, messages: List[Message], tool_call_id: str, tool_response: str) -> Dict[str, Any]:
        """处理工具响应"""
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
        
        # 添加工具响应
        tool_message = Message(
            role="tool",
            content=tool_response,
            tool_call_id=tool_call_id
        )
        messages.append(tool_message)
        
        # 转换Message对象为字典
        messages_dict = [msg.model_dump() for msg in messages]
        
        payload = {
            "model": self.model_name,
            "messages": messages_dict,
            "temperature": 0.7
        }
        
        response = requests.post(
            f"{self.base_url}/chat/completions",
            headers=headers,
            json=payload,
            timeout=self.timeout
        )
        
        response.raise_for_status()
        return response.json()
