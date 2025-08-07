import requests
import json
import platform
from datetime import datetime
import os

def get_hosts_path():
    """根据操作系统返回hosts文件路径"""
    system = platform.system()
    if system == "Windows":
        return r"C:\Windows\System32\drivers\etc\hosts"
    elif system in ["Linux", "Darwin"]:  # Darwin是macOS的系统名称
        return "/etc/hosts"
    else:
        return None

def get_shell_command(ip, hosts_path):
    """根据操作系统生成相应的shell命令"""
    system = platform.system()
    domains = [
        "github.com",
        "github.global.ssl.fastly.net",
        "assets-cdn.github.com"
    ]
    
    commands = []
    for domain in domains:
        if system == "Windows":
            # Windows命令，使用echo追加
            commands.append(f'echo "{ip} {domain}" >> "{hosts_path}"')
        else:
            # Linux/macOS命令，需要sudo，使用echo和tee
            commands.append(f'echo "{ip} {domain}" | sudo tee -a "{hosts_path}" > /dev/null')
    
    # 添加刷新DNS缓存的命令
    if system == "Windows":
        commands.append("ipconfig /flushdns")
    elif system == "Linux":
        # 大多数Linux系统使用systemd-resolved
        commands.append("sudo systemctl restart systemd-resolved")
    elif system == "Darwin":  # macOS
        commands.append("sudo dscacheutil -flushcache; sudo killall -HUP mDNSResponder")
    
    # 连接所有命令
    if system == "Windows":
        return " && ".join(commands)
    else:
        return " && ".join(commands)

def save_commands_to_file(commands, system, ip_index):
    """将命令保存到文件，包含IP索引标识"""
    # 根据操作系统确定文件名和扩展名，添加IP索引
    if system == "Windows":
        filename = f"github_hosts_setup_ip{ip_index}.bat"
    else:
        filename = f"github_hosts_setup_ip{ip_index}.sh"
    
    try:
        with open(filename, "w", encoding="utf-8") as f:
            if system != "Windows":
                # 为shell脚本添加shebang
                f.write("#!/bin/bash\n\n")
            f.write(commands)
        
        # 为非Windows系统添加可执行权限
        if system != "Windows":
            os.chmod(filename, 0o755)
            
        print(f"\n命令已成功保存到文件: {os.path.abspath(filename)}")
        print(f"提示: 运行前请确保拥有适当的权限")
    except IOError as e:
        print(f"\n保存命令到文件失败: {str(e)}")

def check_system():
    """检查当前操作系统并给出提示"""
    system = platform.system()
    arch = platform.architecture()[0]
    
    print(f"检测到操作系统: {system} ({arch})")
    if system not in ["Windows", "Linux", "Darwin"]:
        print("警告：此脚本可能在您的操作系统上无法正常工作")

def fetch_github_ips():
    """从GitHub API获取IP地址信息"""
    urls = [
        "https://api.github.com/meta",
        "https://raw.githubusercontent.com/github/gh-pages/master/ip.json"
    ]
    
    results = {}
    
    for url in urls:
        try:
            print(f"正在从 {url} 获取数据...")
            response = requests.get(url, timeout=10)
            response.raise_for_status()  # 检查请求是否成功
            data = response.json()
            results[url] = data
            print(f"成功获取 {url} 的数据")
        except requests.exceptions.RequestException as e:
            print(f"获取 {url} 数据失败: {str(e)}")
            results[url] = None
    
    return results

def parse_ip_data(data):
    """解析IP数据，提取所有IP地址和网段"""
    ip_addresses = []
    
    # 递归函数用于提取所有IP相关信息
    def extract_ips(obj):
        if isinstance(obj, dict):
            for key, value in obj.items():
                extract_ips(value)
        elif isinstance(obj, list):
            for item in obj:
                extract_ips(item)
        elif isinstance(obj, str) and (":" in obj or "." in obj):
            # 简单判断是否为IP地址或网段
            ip_addresses.append(obj)
    
    for url, content in data.items():
        if content:
            extract_ips(content)
    
    # 去重并排序
    unique_ips = sorted(list(set(ip_addresses)))
    return unique_ips

def main():
    print("=== GitHub IP地址获取工具 ===")
    print(f"当前时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # 检查系统
    check_system()
    system = platform.system()
    
    # 获取hosts文件路径
    hosts_path = get_hosts_path()
    if not hosts_path:
        print("不支持的操作系统，无法生成配置命令")
        return
    
    # 获取IP数据
    ip_data = fetch_github_ips()
    
    # 解析IP地址
    if any(ip_data.values()):  # 检查是否有任何有效数据
        ip_list = parse_ip_data(ip_data)
        print(f"\n共找到 {len(ip_list)} 个唯一的IP地址/网段:")
        
        # 打印前10个和最后10个IP地址
        if len(ip_list) <= 20:
            for ip in ip_list:
                print(ip)
        else:
            print("前10个:")
            for ip in ip_list[:10]:
                print(ip)
            print("...")
            print("最后10个:")
            for ip in ip_list[-10:]:
                print(ip)
        
        # 定义要保存的IP索引（1-based）
        indices_to_save = [1, 10, 20]
        
        # 为每个要保存的IP生成命令并保存到文件
        for index in indices_to_save:
            # 转换为0-based索引
            idx = index - 1
            # 检查索引是否有效
            if idx < len(ip_list):
                ip = ip_list[idx]
                # 处理可能的网段格式（只取网段的基础IP）
                if '/' in ip:
                    ip = ip.split('/')[0]
                
                print(f"\n使用第{index}个IP地址: {ip}")
                command = get_shell_command(ip, hosts_path)
                print(f"\n为第{index}个IP生成的配置命令：")
                print(command)
                
                # 保存命令到文件，包含IP索引
                save_commands_to_file(command, system, index)
            else:
                print(f"\n警告：IP列表中没有第{index}个IP地址（仅找到{len(ip_list)}个IP）")
        
        # 提示权限要求
        if system != "Windows":
            print("\n注意：Linux/macOS系统需要使用sudo权限执行脚本")
        else:
            print("\n注意：Windows系统需要以管理员身份运行命令提示符并执行批处理文件")
    else:
        print("无法获取任何IP地址数据")

if __name__ == "__main__":
    main()
