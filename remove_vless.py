import yaml
import sys
import os

def sanitize_config(input_path, output_path):
    """
    读取Clash配置文件，移除VLESS节点及其在策略组中的引用，并保存为新文件。

    :param input_path: 原始配置文件的路径
    :param output_path: 清理后配置文件的保存路径
    """
    print(f"[*] 正在读取配置文件: {input_path}")
    
    # 输入文件存在的检查已移至主程序部分，此处保留以防函数被独立调用
    if not os.path.exists(input_path):
        print(f"[!] 错误: 输入文件 '{input_path}' 未找到。")
        return

    try:
        with open(input_path, 'r', encoding='utf-8') as f:
            content = f.read()
            data = yaml.safe_load(content)
    except Exception as e:
        print(f"[!] 错误: 读取或解析YAML文件失败: {e}")
        return

    if not isinstance(data, dict) or 'proxies' not in data:
        print("[!] 错误: 这不是一个有效的Clash配置文件（缺少 'proxies' 部分）。")
        return

    original_proxies = data.get('proxies', [])
    supported_proxies = [p for p in original_proxies if isinstance(p, dict) and p.get('type') != 'vless']
    
    removed_count = len(original_proxies) - len(supported_proxies)

    if removed_count == 0:
        print("[*] 文件中未发现VLESS节点，无需处理。")
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"[*] 已将原始内容直接复制到: {output_path}")
        except Exception as e:
            print(f"[!] 错误: 写入文件时出错: {e}")
        return

    print(f"[*] 发现并移除了 {removed_count} 个 VLESS 节点。")
    
    data['proxies'] = supported_proxies

    supported_proxy_names = {p['name'] for p in supported_proxies}
    group_names = {g['name'] for g in data.get('proxy-groups', []) if isinstance(g, dict)}
    valid_members = supported_proxy_names.union(group_names)

    if 'proxy-groups' in data and isinstance(data['proxy-groups'], list):
        print("[*] 正在清理策略组中的无效节点引用...")
        for group in data['proxy-groups']:
            if isinstance(group, dict) and 'proxies' in group and isinstance(group['proxies'], list):
                original_group_proxies = group.get('proxies', [])
                special_keywords = {'DIRECT', 'REJECT'}
                cleaned_group_proxies = [
                    name for name in original_group_proxies if name in valid_members or name in special_keywords
                ]
                group['proxies'] = cleaned_group_proxies

    try:
        with open(output_path, 'w', encoding='utf-8') as f:
            yaml.dump(data, f, allow_unicode=True, sort_keys=False)
        print(f"[✓] 清理完成！已将兼容的配置写入: {output_path}")
    except Exception as e:
        print(f"[!] 错误: 写入新的配置文件失败: {e}")

# --- 修改: 主程序执行逻辑 ---
if __name__ == "__main__":
    # 1. 提示用户输入文件路径
    # .strip() 用于移除用户可能意外输入的前后空格
    # .strip("'\"") 用于移除用户从某些系统拖拽文件时可能带上的引号
    input_file = input("请输入要处理的Clash配置文件路径: ").strip().strip("'\"")

    # 2. 验证输入
    if not input_file:
        print("[!] 未输入路径，程序已退出。")
        sys.exit(1)
    
    if not os.path.exists(input_file):
        print(f"[!] 错误: 文件 '{input_file}' 未找到。")
        sys.exit(1)

    # 3. 自动生成输出文件名
    # os.path.splitext 会将路径分割成 "文件名" 和 ".扩展名" 两部分
    # 例如 'my/path/config.yaml' -> ('my/path/config', '.yaml')
    file_root, file_ext = os.path.splitext(input_file)
    output_file = f"{file_root}_modified{file_ext}"

    print(f"[*] 自动生成的输出文件名为: {output_file}")

    # 4. 调用核心处理函数
    sanitize_config(input_file, output_file)