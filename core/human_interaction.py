import time
from typing import Dict, Any, Optional

class HumanInteraction:
    def __init__(self, default_timeout: int = 60, auto_confirm: bool = False):
        self.default_timeout = default_timeout
        self.auto_confirm = auto_confirm
        self.always_settings = {
            "file_write": False,
            "file_edit": False,
            "bash": False,
            "command": False,
            "per_file_rules": {}
        }
        # 只读操作不需要确认
        self.read_only_tools = ["file_read", "glob", "agrep", "ls"]
    
    def confirm(self, message: str, tool_name: str = "", file_path: str = "") -> bool:
        """确认操作"""
        # 检查是否是只读操作，不需要确认
        if tool_name in self.read_only_tools:
            return True
        
        # 检查是否在always列表中
        if self._is_always_allowed(tool_name, file_path):
            return True
        
        # 如果是自动确认模式，直接返回True
        if self.auto_confirm:
            print(f"[cyan]自动确认操作:[/cyan] {message}")
            return True
        
        # 显示确认信息
        print(f"\n{message}")
        print("[1] 确认 (仅此一次)")
        print("[2] 拒绝")
        
        # 检查是否可以设置always
        if self._can_set_always(tool_name):
            print("[3] 总是允许此操作")
            if file_path:
                print("[4] 总是允许此文件")
        
        # 获取用户输入
        try:
            choice = input("请选择 (1-4): ").strip()
            
            if choice == "1":
                return True
            elif choice == "2":
                return False
            elif choice == "3" and self._can_set_always(tool_name):
                self.always_settings[tool_name] = True
                print(f"已设置总是允许 {tool_name} 操作")
                return True
            elif choice == "4" and self._can_set_always(tool_name) and file_path:
                if tool_name not in self.always_settings["per_file_rules"]:
                    self.always_settings["per_file_rules"][tool_name] = []
                self.always_settings["per_file_rules"][tool_name].append(file_path)
                print(f"已设置总是允许对文件 {file_path} 的 {tool_name} 操作")
                return True
            else:
                return False
        except KeyboardInterrupt:
            print("\n操作被中断")
            return False
        except Exception:
            return False

    def ask_question(self, question: str, options: list = None, timeout: int = None) -> Any:
        """询问问题"""
        print(f"\n{question}")
        
        if options:
            for i, option in enumerate(options, 1):
                print(f"[{i}] {option}")
            
            try:
                choice = input("请选择 (1-{}): ".format(len(options))).strip()
                if choice.isdigit():
                    idx = int(choice) - 1
                    if 0 <= idx < len(options):
                        return options[idx]
            except Exception:
                pass
        else:
            try:
                return input("请输入: ").strip()
            except Exception:
                pass
        
        return None

    def _is_always_allowed(self, tool_name: str, file_path: str) -> bool:
        """检查是否总是允许"""
        # 检查全局设置
        if self.always_settings.get(tool_name, False):
            return True
        
        # 检查文件级设置
        if file_path and tool_name in self.always_settings["per_file_rules"]:
            return file_path in self.always_settings["per_file_rules"][tool_name]
        
        return False

    def _can_set_always(self, tool_name: str) -> bool:
        """检查是否可以设置always"""
        # 高风险操作不允许设置always
        high_risk_tools = ["file_delete"]
        return tool_name not in high_risk_tools
    
    def get_always_settings(self) -> Dict[str, Any]:
        """获取always设置"""
        return self.always_settings
    
    def set_always_settings(self, settings: Dict[str, Any]):
        """设置always设置"""
        self.always_settings.update(settings)
