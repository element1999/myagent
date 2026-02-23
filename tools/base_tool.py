# 工具基类
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional


class BaseTool(ABC):
    """工具基类"""
    
    def __init__(self):
        self.name = self.__class__.__name__.replace('Tool', '').lower()
        self.description = ""
    
    @abstractmethod
    def run(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """执行工具"""
        pass
    
    def get_info(self) -> Dict[str, Any]:
        """获取工具信息"""
        return {
            "name": self.name,
            "description": self.description,
            "params": {}
        }
