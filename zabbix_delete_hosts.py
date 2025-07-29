#!/usr/bin/env python3
"""
Zabbix 批量删除主机脚本
根据问题名称查找并删除相关主机
"""

import requests
import sys
import time
from urllib.parse import urlparse, parse_qs
import json
import getpass

# 配置信息
ZABBIX_URL = "http://10.20.120.239"
ZABBIX_API_URL = f"{ZABBIX_URL}/api_jsonrpc.php"


def get_auth_token(username, password):
    """获取 Zabbix API 认证令牌"""
    payload = {
        "jsonrpc": "2.0",
        "method": "user.login",
        "params": {
            "user": username,
            "password": password
        },
        "id": 1
    }

    response = requests.post(ZABBIX_API_URL, json=payload)
    result = response.json()

    if "error" in result:
        print(f"认证失败: {result['error']['data']}")
        return None

    return result["result"]


def get_hosts_with_problems(auth_token, search_name="Zabbix cant't get data (for 3m ）(or nodata for 3m )"):
    """获取有特定问题的所有主机"""
    # 首先获取所有匹配的问题
    payload = {
        "jsonrpc": "2.0",
        "method": "problem.get",
        "params": {
            "output": ["eventid", "objectid", "name"],
            "search": {
                "name": search_name
            },
            "selectHosts": ["hostid", "host", "name", "status"],
            "sortfield": ["eventid"],
            "sortorder": "DESC"
        },
        "auth": auth_token,
        "id": 2
    }

    response = requests.post(ZABBIX_API_URL, json=payload)
    result = response.json()

    if "error" in result:
        print(f"获取问题列表失败: {result['error']['data']}")
        return []

    # 收集所有受影响的主机（去重）
    hosts_dict = {}
    problems = result["result"]

    for problem in problems:
        # 通过触发器获取主机信息
        trigger_payload = {
            "jsonrpc": "2.0",
            "method": "trigger.get",
            "params": {
                "triggerids": problem["objectid"],
                "output": ["triggerid"],
                "selectHosts": ["hostid", "host", "name", "status"]
            },
            "auth": auth_token,
            "id": 3
        }

        trigger_response = requests.post(ZABBIX_API_URL, json=trigger_payload)
        trigger_result = trigger_response.json()

        if "result" in trigger_result and trigger_result["result"]:
            for trigger in trigger_result["result"]:
                if "hosts" in trigger:
                    for host in trigger["hosts"]:
                        hosts_dict[host["hostid"]] = host

    return list(hosts_dict.values())


def check_host_has_only_template_10124(auth_token, hostid):
    """检查主机是否仅关联了模板ID 10124"""
    payload = {
        "jsonrpc": "2.0",
        "method": "host.get",
        "params": {
            "hostids": hostid,
            "output": ["hostid"],
            "selectParentTemplates": ["templateid", "name"]
        },
        "auth": auth_token,
        "id": 6
    }
    
    response = requests.post(ZABBIX_API_URL, json=payload)
    result = response.json()
    
    if "error" in result or not result.get("result"):
        return False
    
    host_data = result["result"][0]
    templates = host_data.get("parentTemplates", [])
    
    # 检查是否只有一个模板，且该模板ID为10124
    if len(templates) == 1 and templates[0]["templateid"] == "10124":
        return True
    
    return False


def delete_host(auth_token, hostid):
    """删除指定主机"""
    payload = {
        "jsonrpc": "2.0",
        "method": "host.delete",
        "params": [hostid],
        "auth": auth_token,
        "id": 4
    }

    response = requests.post(ZABBIX_API_URL, json=payload)
    result = response.json()

    if "error" in result:
        return False, result['error']['data']

    return True, "成功"


def get_host_details(auth_token, hostid):
    """获取主机详细信息"""
    payload = {
        "jsonrpc": "2.0",
        "method": "host.get",
        "params": {
            "hostids": hostid,
            "output": ["hostid", "host", "name", "status"],
            "selectInterfaces": ["ip", "dns", "port"],
            "selectGroups": ["name"],
            "selectParentTemplates": ["name"]
        },
        "auth": auth_token,
        "id": 5
    }

    response = requests.post(ZABBIX_API_URL, json=payload)
    result = response.json()

    if "result" in result and result["result"]:
        return result["result"][0]
    return None


def main():
    print("=== Zabbix 批量删除主机脚本 ===")
    print(f"目标服务器: {ZABBIX_URL}")
    print("搜索问题: Zabbix cant't get data (for 3m ）(or nodata for 3m )")
    print()

    # 获取用户凭据
    username = 'jiajun.ma'
    password = 'Abc000425.'

    # 获取认证令牌
    print("\n正在连接到 Zabbix API...")
    auth_token = get_auth_token(username, password)
    if not auth_token:
        sys.exit(1)

    print("认证成功！")

    # 获取有问题的主机列表
    print("\n正在查找有相关问题的主机...")
    hosts = get_hosts_with_problems(auth_token)

    if not hosts:
        print("没有找到有相关问题的主机。")
        return

    print(f"\n找到 {len(hosts)} 个有相关问题的主机")
    
    # 过滤只有模板ID 10124的主机
    print("\n正在过滤仅关联模板ID 10124的主机...")
    filtered_hosts = []
    excluded_hosts = []
    
    for host in hosts:
        if check_host_has_only_template_10124(auth_token, host['hostid']):
            filtered_hosts.append(host)
        else:
            excluded_hosts.append(host)
    
    print(f"过滤结果: {len(filtered_hosts)} 个主机仅关联模板ID 10124，{len(excluded_hosts)} 个主机有其他模板关联")
    
    if not filtered_hosts:
        print("\n没有找到仅关联模板ID 10124的主机。")
        if excluded_hosts:
            print(f"注意: 有 {len(excluded_hosts)} 个主机因为关联了其他模板而被排除。")
        return
    
    # 使用过滤后的主机列表
    hosts = filtered_hosts
    
    print(f"\n将要删除 {len(hosts)} 个仅关联模板ID 10124的主机:")
    print("-" * 80)
    print(f"{'序号':<5} {'主机ID':<10} {'主机名':<30} {'显示名':<30} {'状态':<10}")
    print("-" * 80)

    status_map = {"0": "已启用", "1": "已禁用"}

    for i, host in enumerate(hosts):
        status = status_map.get(host.get('status', ''), host.get('status', ''))
        print(f"{i + 1:<5} {host['hostid']:<10} {host['host']:<30} {host.get('name', ''):<30} {status:<10}")

    # 显示更详细的信息
    print("\n是否查看主机详细信息? (y/n): ", end="")
    if input().lower() == 'y':
        for i, host in enumerate(hosts[:5]):  # 只显示前5个的详细信息
            details = get_host_details(auth_token, host['hostid'])
            if details:
                print(f"\n主机 {i + 1} 详细信息:")
                print(f"  主机名: {details['host']}")
                print(f"  显示名: {details.get('name', 'N/A')}")
                if details.get('interfaces'):
                    for interface in details['interfaces']:
                        print(f"  IP地址: {interface.get('ip', 'N/A')}")
                        print(f"  DNS: {interface.get('dns', 'N/A')}")
                if details.get('groups'):
                    print(f"  主机组: {', '.join([g['name'] for g in details['groups']])}")
                if details.get('parentTemplates'):
                    print(f"  模板: {', '.join([t['name'] for t in details['parentTemplates']])}")

        if len(hosts) > 5:
            print(f"\n... 还有 {len(hosts) - 5} 个主机未显示详细信息")

    # 确认删除
    print(f"\n警告: 即将删除 {len(hosts)} 个仅关联模板ID 10124的主机!")
    print("注意: 删除主机将同时删除其所有历史数据、监控项、触发器等!")
    print("过滤条件: 主机必须仅关联模板ID 10124，没有其他模板")
    confirm = input("确定要继续吗? (输入 'DELETE-ALL' 确认): ")

    if confirm != "DELETE-ALL":
        print("操作已取消。")
        return

    # 批量删除
    print("\n开始批量删除主机...")
    success_count = 0
    fail_count = 0

    for i, host in enumerate(hosts):
        success, message = delete_host(auth_token, host['hostid'])

        if success:
            success_count += 1
            print(f"\r进度: {i + 1}/{len(hosts)} (成功: {success_count}, 失败: {fail_count})", end="")
        else:
            fail_count += 1
            print(f"\n删除主机 {host['host']} (ID: {host['hostid']}) 失败: {message}")

        # 避免请求过快
        if i % 5 == 0:
            time.sleep(0.2)

    print(f"\n\n删除完成!")
    print(f"成功: {success_count}")
    print(f"失败: {fail_count}")


if __name__ == "__main__":
    main()