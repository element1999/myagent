#!/usr/bin/env python3
"""测试refresh knowledge命令"""

import os
import shutil
from core.agent import Agent

def test_refresh_knowledge():
    """测试refresh knowledge命令"""
    print("测试refresh knowledge命令...")
    
    # 创建测试知识库目录
    test_dir = "test_knowledge"
    if not os.path.exists(test_dir):
        os.makedirs(test_dir)
    
    # 创建测试文档
    test_docs = [
        ("test1.txt", "这是测试文档1的内容，包含一些测试信息。"),
        ("test2.md", "# 测试文档2\n\n这是一个Markdown格式的测试文档。\n\n## 章节1\n\n内容1\n\n## 章节2\n\n内容2"),
        ("test3.py", "# 测试Python文件\ndef hello():\n    print('Hello, world!')\n\nif __name__ == '__main__':\n    hello()")
    ]
    
    for filename, content in test_docs:
        with open(os.path.join(test_dir, filename), 'w', encoding='utf-8') as f:
            f.write(content)
    
    print(f"\n创建了测试知识库目录: {test_dir}")
    print(f"添加了 {len(test_docs)} 个测试文档")
    
    # 创建Agent实例
    agent = Agent(auto_confirm=True)
    
    # 测试刷新知识库
    print("\n测试刷新知识库...")
    loaded_count = agent.refresh_knowledge(test_dir)
    
    print(f"\n刷新知识库完成，加载了 {loaded_count} 个文档")
    
    # 测试向量搜索
    print("\n测试向量搜索...")
    response = agent.process_message("测试文档的内容是什么？")
    
    print("\n搜索结果:")
    print(response)
    
    # 清理测试目录
    shutil.rmtree(test_dir)
    print(f"\n清理了测试知识库目录: {test_dir}")
    
    print("\nrefresh knowledge命令测试完成！")

if __name__ == "__main__":
    test_refresh_knowledge()
