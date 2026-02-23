# 测试 claude.md 文件的记忆处理
from core.agent import Agent

if __name__ == "__main__":
    print("测试读取 claude.md 文件并添加到长期记忆...")
    agent = Agent(auto_confirm=True)
    
    # 测试1：模拟一般任务读取 claude.md 文件
    print("\n测试1：模拟一般任务读取 claude.md 文件")
    result = agent.execute_tool_call({
        "thought": "需要查看项目摘要",
        "name": "file_read",
        "params": {
            "file_path": "claude.md"
        }
    })
    print('结果:', '成功' if 'success' in result else '失败')
    
    # 查看长期记忆
    print("\n查看长期记忆...")
    memories = agent.memory_manager.search_long_term('项目摘要')
    print('长期记忆中的项目摘要数量:', len(memories))
    if memories:
        print('第一个记忆项:', memories[0].content[:200], '...')
    
    # 测试2：模拟 init 命令读取 claude.md 文件
    print("\n测试2：模拟 init 命令读取 claude.md 文件")
    result2 = agent.execute_tool_call({
        "thought": "需要查看生成的claude.md文件内容",
        "name": "file_read",
        "params": {
            "file_path": "claude.md"
        }
    })
    print('结果:', '成功' if 'success' in result2 else '失败')
    
    # 再次查看长期记忆
    print("\n再次查看长期记忆...")
    memories2 = agent.memory_manager.search_long_term('项目摘要')
    print('长期记忆中的项目摘要数量:', len(memories2))
    if memories2:
        print('第一个记忆项:', memories2[0].content[:200], '...')
    
    # 测试3：检查记忆数量是否没有增加
    print("\n测试3：检查记忆数量是否没有增加")
    if len(memories2) == len(memories):
        print("✅ 成功：init 命令读取 claude.md 文件时没有添加到长期记忆")
    else:
        print("❌ 失败：init 命令读取 claude.md 文件时添加到了长期记忆")
