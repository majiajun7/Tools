#!/usr/bin/python3
#-*-coding=utf-8-*-

import argparse
import subprocess
import json



parser = argparse.ArgumentParser(description='Monitor Nginx server traffic')
parser.add_argument('host_name', help='Zabbix host name to monitor')
args = parser.parse_args()

# 运行命令以从Nginx配置文件中获取server_name值
output = subprocess.check_output(["sudo", "nginx", "-T"])
# output = open('nginx.conf', 'r', encoding='utf-8').read()

# 解析输出以查找所有server_name值
server_names = []
for line in output.splitlines():
    line = line.decode("utf-8")
    if "server_name " in line:
        print(line)
        server_name = line.split()[1].strip(";")
        server_names.append(server_name)

# 创建一个包含所有server_name值的字典
data = {"data": []}
for i, server_name in enumerate(server_names):
    item = {"{#SERVERNAME}": server_name}
    data["data"].append(item)

# 将字典转换为JSON格式
json_data = json.dumps(data)

# 打印JSON数据
# print(json_data)

# 将JSON数据发送到Zabbix服务器
subprocess.run(["zabbix_sender", "-z", "10.20.120.238", "-s", args.host_name, "-k", "nginx.servername.discovery", "-o", json_data])
