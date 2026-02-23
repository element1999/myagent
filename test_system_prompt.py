#!/usr/bin/env python3
"""测试动态系统提示"""

from core.agent import Agent

def test_system_prompt():
    """测试系统提示是否动态包含所有工具"""
    print("测试动态系统提示...")
    
    # 创建Agent实例
    agent = Agent(auto_confirm=True)
    
    # 获取系统提示
    system_prompt = agent._get_system_prompt()
    
    print("\n系统提示内容:")
    print("=" * 80)
    print(system_prompt)
    print("=" * 80)
    
    # 检查是否包含所有工具
    print("\n检查是否包含所有工具...")
    
    # 获取所有工具信息
    tool_manager = agent.tool_manager
    tools_info = tool_manager.list_tools()
    
    print(f"\n工具管理器中共有 {len(tools_info)} 个工具:")
    for tool_info in tools_info:
        tool_name = tool_info['name']
        tool_desc = tool_info['description']
        print(f"- {tool_name}: {tool_desc}")
        
        # 检查系统提示中是否包含该工具
        if tool_name in system_prompt:
            print(f"  ✓ 工具 {tool_name} 在系统提示中找到")
        else:
            print(f"  ✗ 工具 {tool_name} 在系统提示中未找到")
    
    print("\n系统提示测试完成！")

if __name__ == "__main__":
    test_system_prompt()
