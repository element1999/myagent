# 配置管理模块
from typing import Dict, Any, Optional, List
from pydantic_settings import BaseSettings, SettingsConfigDict
import yaml
import os


class ModelConfig(BaseSettings):
    """模型配置"""
    provider: str = "zhipu"
    model: str = "glm-4.6v"
    api_key: str = "your_api_key_here"
    base_url: str = "https://open.bigmodel.cn/api/mcp/v1"
    timeout: int = 30
    max_retries: int = 3
    temperature: float = 0.7


class ToolItem(BaseSettings):
    """工具项"""
    name: str
    description: str
    params: dict


class ToolConfig(BaseSettings):
    """工具配置"""
    enabled: bool = True
    list: List[ToolItem] = []


class ShortTermMemoryConfig(BaseSettings):
    """短期记忆配置"""
    max_items: int = 100


class LongTermMemoryConfig(BaseSettings):
    """长期记忆配置"""
    enabled: bool = True
    max_size: int = 1000


class MemoryConfig(BaseSettings):
    """记忆配置"""
    short_term: ShortTermMemoryConfig = ShortTermMemoryConfig()
    long_term: LongTermMemoryConfig = LongTermMemoryConfig()


class HumanInteractionConfig(BaseSettings):
    """人工交互配置"""
    confirmations: bool = True
    always_confirm: bool = False


class LoggingConfig(BaseSettings):
    """日志配置"""
    level: str = "INFO"
    format: str = "JSON"


class Config(BaseSettings):
    """总配置"""
    model: ModelConfig = ModelConfig()
    tools: ToolConfig = ToolConfig()
    memory: MemoryConfig = MemoryConfig()
    human_interaction: HumanInteractionConfig = HumanInteractionConfig()
    logging: LoggingConfig = LoggingConfig()
    
    model_config = SettingsConfigDict(extra="allow")


class ConfigManager:
    """配置管理器"""
    
    def __init__(self, config_path: Optional[str] = None):
        self.config_path = config_path or os.path.join(os.path.dirname(__file__), "..", "config", "config.yaml")
        self.config = self._load_config()
    
    def _load_config(self) -> Config:
        """加载配置"""
        # 从YAML文件加载配置
        if os.path.exists(self.config_path):
            with open(self.config_path, 'r', encoding='utf-8') as f:
                yaml_config = yaml.safe_load(f)
                
            # 转换为Config对象
            return Config(**yaml_config)
        else:
            # 使用默认配置
            return Config()
    
    def get_config(self) -> Config:
        """获取配置"""
        return self.config
    
    def get(self, key: str, default: Any = None) -> Any:
        """获取配置值"""
        parts = key.split('.')
        value = self.config
        
        for part in parts:
            if hasattr(value, part):
                value = getattr(value, part)
            else:
                return default
        
        return value
