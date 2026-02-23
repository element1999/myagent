#!/usr/bin/env python3
"""测试网络搜索工具"""

from tools.tool_manager import ToolManager

def test_web_search():
    """测试网络搜索功能"""
    print("测试网络搜索工具...")
    
    # 创建工具管理器实例（自动确认模式）
    tool_manager = ToolManager(auto_confirm=True)
    
    # 测试Google搜索
    print("\n1. 测试Google搜索...")
    google_result = tool_manager.run_tool('websearch', {
        'query': '2026年北京冬奥会',
        'engine': 'google',
        'max_results': 3,
        'language': 'zh-CN'
    })
    
    if 'success' in google_result and google_result['success']:
        print("Google搜索成功！")
        print(f"搜索查询: {google_result['query']}")
        print(f"搜索引擎: {google_result['engine']}")
        print(f"结果数: {len(google_result['results'])}")
        print("搜索结果:")
        for i, result in enumerate(google_result['results'], 1):
            print(f"{i}. {result['title']}")
            print(f"   URL: {result['url']}")
            print(f"   摘要: {result['snippet']}")
    else:
        print(f"Google搜索失败: {google_result.get('error', '未知错误')}")
    
    # 测试Bing搜索
    print("\n2. 测试Bing搜索...")
    bing_result = tool_manager.run_tool('websearch', {
        'query': '人工智能最新进展',
        'engine': 'bing',
        'max_results': 2,
        'language': 'zh-CN'
    })
    
    if 'success' in bing_result and bing_result['success']:
        print("Bing搜索成功！")
        print(f"搜索查询: {bing_result['query']}")
        print(f"搜索引擎: {bing_result['engine']}")
        print(f"结果数: {len(bing_result['results'])}")
        print("搜索结果:")
        for i, result in enumerate(bing_result['results'], 1):
            print(f"{i}. {result['title']}")
            print(f"   URL: {result['url']}")
            print(f"   摘要: {result['snippet']}")
    else:
        print(f"Bing搜索失败: {bing_result.get('error', '未知错误')}")
    
    # 测试百度搜索
    print("\n3. 测试百度搜索...")
    baidu_result = tool_manager.run_tool('websearch', {
        'query': 'Python编程教程',
        'engine': 'baidu',
        'max_results': 4,
        'language': 'zh-CN'
    })
    
    if 'success' in baidu_result and baidu_result['success']:
        print("百度搜索成功！")
        print(f"搜索查询: {baidu_result['query']}")
        print(f"搜索引擎: {baidu_result['engine']}")
        print(f"结果数: {len(baidu_result['results'])}")
        print("搜索结果:")
        for i, result in enumerate(baidu_result['results'], 1):
            print(f"{i}. {result['title']}")
            print(f"   URL: {result['url']}")
            print(f"   摘要: {result['snippet']}")
    else:
        print(f"百度搜索失败: {baidu_result.get('error', '未知错误')}")
    
    # 测试缓存功能
    print("\n4. 测试缓存功能...")
    cached_result = tool_manager.run_tool('websearch', {
        'query': '2026年北京冬奥会',
        'engine': 'google',
        'max_results': 3,
        'language': 'zh-CN'
    })
    
    if 'success' in cached_result and cached_result['success']:
        print("缓存测试成功！")
        print(f"是否使用缓存: {cached_result.get('cached', False)}")
        print(f"搜索查询: {cached_result['query']}")
    else:
        print(f"缓存测试失败: {cached_result.get('error', '未知错误')}")
    
    print("\n网络搜索工具测试完成！")

if __name__ == "__main__":
    test_web_search()
