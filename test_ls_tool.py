# 测试LS工具
from tools.tool_manager import ToolManager

if __name__ == "__main__":
    print("测试LS工具...")
    tm = ToolManager(auto_confirm=True)
    
    # 测试1：查看当前目录
    print("\n测试1：查看当前目录")
    result = tm.run_tool('ls', {'path': '.'})
    print('结果:', '成功' if 'success' in result else '失败')
    if 'success' in result:
        print('目录:', result['path'])
        print('子目录:', result['directories'])
        print('文件:', result['files'])
        print('总子目录数:', result['total_directories'])
        print('总文件数:', result['total_files'])
    else:
        print('错误:', result.get('error', '未知错误'))
    
    # 测试2：查看core目录
    print("\n测试2：查看core目录")
    result = tm.run_tool('ls', {'path': 'core'})
    print('结果:', '成功' if 'success' in result else '失败')
    if 'success' in result:
        print('目录:', result['path'])
        print('子目录:', result['directories'])
        print('文件:', result['files'])
        print('总子目录数:', result['total_directories'])
        print('总文件数:', result['total_files'])
    else:
        print('错误:', result.get('error', '未知错误'))
    
    # 测试3：查看tools目录
    print("\n测试3：查看tools目录")
    result = tm.run_tool('ls', {'path': 'tools'})
    print('结果:', '成功' if 'success' in result else '失败')
    if 'success' in result:
        print('目录:', result['path'])
        print('子目录:', result['directories'])
        print('文件:', result['files'])
        print('总子目录数:', result['total_directories'])
        print('总文件数:', result['total_files'])
    else:
        print('错误:', result.get('error', '未知错误'))
