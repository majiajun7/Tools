"""
这个脚本是用于与Zabbix监控系统的API进行交互的自动化工具。它通过登录Zabbix API来获取授权令牌，然后执行一系列操作，包括获取所有主机群组信息、根据群组ID获取主机列表、创建新的主机群组以及更新主机群组，将主机分配到正确的群组中。

脚本的工作流程如下：

1.登录到Zabbix API并获取授权令牌。
2.获取现有的所有主机群组。
3.遍历每个群组中的主机，根据主机名的特定模式进行匹配。
4.如果主机名与给定模式匹配，则检查其是否已经在正确的群组中。
5.如果主机不在正确的群组中，脚本会在必要时创建新的群组，并将主机移动到该群组。
"""
import re

import requests
import json

# Zabbix API信息
ZABBIX_SERVER = 'http://10.20.120.239/api_jsonrpc.php'
ZABBIX_USERNAME = 'jiajun.ma'
ZABBIX_PASSWORD = 'Abc000425.'

# 主机群组的名称模板，例如 '杭州安恒内部机房-{}'
GROUP_NAME_TEMPLATE = '杭州安恒内部机房-{}'

# 设置请求头部
headers = {
    'Content-Type': 'application/json-rpc'
}

# 登录Zabbix获取授权令牌
def zabbix_login(url, user, password):
    payload = {
        "jsonrpc": "2.0",
        "method": "user.login",
        "params": {
            "user": user,
            "password": password
        },
        "id": 1
    }

    response = requests.post(url, headers=headers, data=json.dumps(payload))
    result = response.json()
    return result.get('result')


# 获取所有群组及其groupids
def get_all_groups(auth_token):
    payload = {
        "jsonrpc": "2.0",
        "method": "hostgroup.get",
        "params": {
            "output": ["groupid", "name"],
        },
        "auth": auth_token,
        "id": 1
    }

    response = requests.post(ZABBIX_SERVER, headers=headers, data=json.dumps(payload))
    result = response.json()
    return result.get('result')


# 通过groupid获取群组下的所有主机
def get_hosts_by_groupid(auth_token, groupid):
    payload = {
        "jsonrpc": "2.0",
        "method": "host.get",
        "params": {
            "output": ["hostid", "name"],
            "groupids": groupid
        },
        "auth": auth_token,
        "id": 1
    }

    response = requests.post(ZABBIX_SERVER, headers=headers, data=json.dumps(payload))
    result = response.json()
    return result.get('result')


# 创建主机群组
def create_host_group(auth_token, group_name):
    payload = {
        "jsonrpc": "2.0",
        "method": "hostgroup.create",
        "params": {
            "name": group_name
        },
        "auth": auth_token,
        "id": 1
    }

    response = requests.post(ZABBIX_SERVER, headers=headers, data=json.dumps(payload))
    result = response.json()
    return result.get('result')


# 更新主机群组
def update_host_group(auth_token, hosts, group_id):
    payload = {
        "jsonrpc": "2.0",
        "method": "hostgroup.massadd",
        "params": {
            "groups": [{"groupid": group_id}],
            "hosts": [{"hostid": host_id} for host_id in hosts],
        },
        "auth": auth_token,
        "id": 1
    }

    response = requests.post(ZABBIX_SERVER, headers=headers, data=json.dumps(payload))
    result = response.json()
    return result.get('result')


# 程序主体
def main():
    # 登录并获取令牌
    auth_token = zabbix_login(ZABBIX_SERVER, ZABBIX_USERNAME, ZABBIX_PASSWORD)
    if not auth_token:
        print("Failed to login to Zabbix API")
        return

    # 获取所有群组及其groupids
    all_groups = get_all_groups(auth_token)

    # 建立一个字典来保存groupid和对应的正则匹配的主机列表
    groupid_to_hosts = {}

    # 正则表达式模式
    pattern = re.compile(r"[A-Z][0-9][0-9]")

    # 遍历所有群组
    for group in all_groups:
        group_name = group['name']
        group_id = group['groupid']

        # 通过groupid获取群组下的所有主机
        hosts_in_group = get_hosts_by_groupid(auth_token, group_id)

        # 检查每个主机的名称，看它的第三个字段是否匹配标准
        for host in hosts_in_group:
            try:
                host_name_parts = host['name'].split('_')
                third_field = host_name_parts[2]  # 获取第三个字段，例如I00
                if pattern.match(third_field):
                    # 保持或更新host-group映射
                    group_name_expected = GROUP_NAME_TEMPLATE.format(third_field)
                    if group_name != group_name_expected:
                        if group_name_expected not in groupid_to_hosts:
                            groupid_to_hosts[group_name_expected] = []
                        groupid_to_hosts[group_name_expected].append(host['hostid'])

            except IndexError:
                print(f"Host name {host['name']} does not have a third field")

    # 更新主机群组关系
    for target_group_name, hosts in groupid_to_hosts.items():
        # 检查目标群组是否存在，不存在则创建
        target_group = next((g for g in all_groups if g['name'] == target_group_name), None)
        if not target_group:
            # 创建群组
            group_creation_result = create_host_group(auth_token, target_group_name)
            target_group_id = group_creation_result['groupids'][0]
            print(f"Created new host group: {target_group_name}")
        else:
            target_group_id = target_group['groupid']

        # 将主机加入正确的群组
        update_result = update_host_group(auth_token, hosts, target_group_id)
        print(f"Updated hosts into group {target_group_name}")

# 运行程序
if __name__ == '__main__':
    main()
