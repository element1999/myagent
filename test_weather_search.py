#!/usr/bin/env python3
"""测试天气查询时的工具选择"""

from core.agent import Agent

def test_weather_search():
    """测试查询天气时的工具选择"""
    print("测试天气查询时的工具选择...")
    
    # 创建Agent实例
    agent = Agent(auto_confirm=True)
    
    # 测试查询北京今天的天气
    print("\n测试查询北京今天的天气...")
    response = agent.process_message("北京今天的天气怎么样？")
    
    print("\n大模型响应:")
    print(response)
    
    # 测试查询上海今天的天气
    print("\n\n测试查询上海今天的天气...")
    response2 = agent.process_message("上海今天的天气怎么样？")
    
    print("\n大模型响应:")
    print(response2)
    
    print("\n天气查询测试完成！")

if __name__ == "__main__":
    test_weather_search()
