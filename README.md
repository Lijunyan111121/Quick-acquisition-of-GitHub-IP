# Quick-acquisition-of-GitHub-IP
GitHub IP 地址配置工具说明文档
一、工具概述
本工具是一个 Python 脚本，用于自动获取 GitHub 相关的 IP 地址信息，并生成适用于 Windows、Linux、macOS 系统的 hosts 配置脚本，帮助用户快速配置 hosts 文件以访问 GitHub 服务。工具会自动检测操作系统类型，生成对应系统的可执行脚本，并包含 DNS 缓存刷新命令，简化配置流程。
二、功能特点
跨平台支持：自动识别 Windows、Linux、macOS 系统，生成对应格式的配置脚本。
IP 地址获取：从 GitHub 官方 API 自动拉取最新的 IP 地址及网段信息。
去重与整理：对获取的 IP 地址进行去重、排序，提取有效基础 IP。
一键配置：生成可直接执行的脚本文件（.bat 或 .sh），包含 hosts 写入和 DNS 刷新命令。
多 IP 备选：默认生成多个 IP 地址对应的配置脚本，方便用户选择可用地址。
三、依赖环境
运行环境：Python 3.x
依赖库：requests（用于网络请求）
其他依赖为 Python 标准库（json、platform、datetime、os）
四、安装步骤
确保已安装 Python 3.x（可通过 python --version 或 python3 --version 验证）。
安装依赖库：
pip install requests
# 或使用 pip3（根据系统配置）
pip3 install requests

下载脚本文件 main.py 到本地。
五、使用方法
打开终端（命令提示符 / 终端），进入脚本所在目录。
运行脚本：
python main.py
# 或
python3 main.py

脚本执行完成后，会生成可执行配置文件（如 github_hosts_setup_ip1.bat 或 github_hosts_setup_ip1.sh）。
执行生成的脚本：
Windows：右键 “命令提示符”，选择 “以管理员身份运行”，导航到脚本目录，执行 .bat 文件（如 github_hosts_setup_ip1.bat）。
Linux/macOS：在终端中使用 sudo 权限运行 .sh 文件（如 sudo ./github_hosts_setup_ip1.sh）。
六、核心功能模块说明
1. 系统与路径处理
get_hosts_path()：根据操作系统返回 hosts 文件路径：
Windows：C:\Windows\System32\drivers\etc\hosts
Linux/macOS：/etc/hosts
check_system()：检测当前操作系统类型及架构（如 32/64 位），并提示不支持的系统。
2. IP 地址获取与解析
fetch_github_ips()：从以下两个来源获取 IP 信息：
GitHub 官方 API：https://api.github.com/meta
GitHub 镜像 IP 列表：https://raw.githubusercontent.com/github/gh-pages/master/ip.json
parse_ip_data()：递归解析获取的 JSON 数据，提取所有 IP 地址及网段，去重后排序。
3. 命令生成与文件保存
get_shell_command(ip, hosts_path)：根据 IP 地址和系统生成命令：
向 hosts 文件添加 IP + 域名 映射（涉及 github.com、github.global.ssl.fastly.net、assets-cdn.github.com）。
生成 DNS 缓存刷新命令（不同系统命令不同）：
Windows：ipconfig /flushdns
Linux：sudo systemctl restart systemd-resolved
macOS：sudo dscacheutil -flushcache; sudo killall -HUP mDNSResponder
save_commands_to_file(commands, system, ip_index)：将命令保存为可执行文件：
Windows 生成 .bat 文件，Linux/macOS 生成 .sh 文件并添加可执行权限（chmod 0o755）。
七、输出文件说明
脚本默认生成 3 个配置文件（若 IP 数量足够），文件名格式为：
Windows：github_hosts_setup_ip[索引].bat（索引为 1、10、20）
Linux/macOS：github_hosts_setup_ip[索引].sh（索引为 1、10、20）
文件内容包含：hosts 写入命令 + DNS 缓存刷新命令，可直接执行。
八、注意事项
权限要求：
配置 hosts 文件需要管理员 /root 权限，执行生成的脚本时需确保权限充足。
网络依赖：工具需要联网获取 IP 信息，若获取失败请检查网络连接。
IP 有效性：IP 地址可能随时间变化，若配置后无法访问 GitHub，建议重新运行工具获取最新 IP。
网段处理：若获取的是网段（如 192.30.253.0/24），工具会自动提取基础 IP（如 192.30.253.0）。
九、常见问题
无法获取 IP 数据：检查网络是否可访问 GitHub 相关 API，或尝试科学上网。
执行脚本后仍无法访问：尝试使用其他索引的配置文件（如 ip10.sh 或 ip20.sh），或重新运行工具更新 IP。
权限错误：确保以管理员 /root 权限执行生成的脚本。
脚本执行失败：检查 hosts 文件路径是否正确（通常默认路径无需修改），或手动检查文件写入权限。
