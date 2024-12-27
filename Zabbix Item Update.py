#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import re
import requests
import json
from collections import defaultdict

# ------------------ 请根据自己环境修改以下变量 ------------------
ZABBIX_URL = "http://10.20.120.239/api_jsonrpc.php"  # Zabbix API地址
ZABBIX_USER = "Admin"
ZABBIX_PASS = "M3rxQQzJr2iNe!2rkSrf"
ZABBIX_HOST_NAME = "10.12.8.19"  # 在其上新建聚合监控项的主机


# ------------------------------------------------------------


def zabbix_api_call(method, params, auth_token=None, request_id=1):
    """
    通用的 Zabbix API 调用
    """
    headers = {"Content-Type": "application/json-rpc"}
    payload = {
        "jsonrpc": "2.0",
        "method": method,
        "params": params,
        "auth": auth_token,
        "id": request_id
    }
    resp = requests.post(ZABBIX_URL, headers=headers, json=payload).json()
    return resp


def get_zabbix_auth_token():
    """
    登录 Zabbix，获取 auth token
    """
    resp = zabbix_api_call("user.login", {
        "user": ZABBIX_USER,
        "password": ZABBIX_PASS
    })
    if "result" not in resp:
        raise Exception(f"无法登录Zabbix，请检查用户名密码: {resp}")
    return resp["result"]


def get_host_id_by_name(auth_token, host_name):
    """
    根据主机名获取 hostid
    """
    resp = zabbix_api_call("host.get", {
        "filter": {"host": [host_name]},
        "output": ["hostid", "host"],
    }, auth_token=auth_token, request_id=2)

    if not resp.get("result"):
        raise Exception(f"未找到主机: {host_name}")
    return resp["result"][0]["hostid"]


def fetch_pdu_items(auth_token, host_id):
    """
    获取指定主机的所有监控项(含标签)
      - selectTags="extend" 用于获取监控项的标签
      - output="extend"    用于获取更多字段
    """
    params = {
        "hostids": [host_id],
        "output": "extend",
        "selectTags": "extend",
        "sortfield": "name",
        "sortorder": "ASC"
    }

    resp = zabbix_api_call("item.get", params, auth_token=auth_token, request_id=3)
    if "result" not in resp:
        raise Exception(f"无法获取 items: {resp}")
    return resp["result"]


def parse_cabinet_from_item(item_name, item_key):
    """
    从 item 的 name/key 中提取机柜名称和 QF 编号。
    示例逻辑：匹配形如 "A01主路(1QF2)" 或 "ActivePower[1qf2]"。
    根据实际命名规则做适配。
    """
    # 先尝试从 name 里解析: e.g. "A01主路(1QF2)空开功率"
    match = re.search(r'([A-J]\d{2})\S*\(\dQF(\d+)\)', item_name, re.IGNORECASE)
    if match:
        cabinet_name = match.group(1).upper()  # A01 or B06
        qf_num = match.group(2)
        if "主路(1QF" in item_name:
            qf_str = f"1qf{qf_num}"
        else:
            qf_str = f"2qf{qf_num}"
        return cabinet_name, qf_str.lower()

    # 如果 name 不符合，就再从 key_ 里解析: e.g. "ActivePower[1qf2]"
    match2 = re.search(r'([AB]\d{2})\w*.*?\[(\dqf\d+)\]', item_key, re.IGNORECASE)
    if match2:
        return match2.group(1).upper(), match2.group(2).lower()

    return None, None


def group_items_by_cabinet(items):
    """
    遍历 items，识别机柜 + QF，将它们分组，并在同一处收集所有tags.

    返回数据结构:
    cabinet_map = {
        "A01": {
            "qf_list": ["1qf2", "2qf2"],
            "tags": [  # 合并后的 tags 列表
               {"tag": "部门", "value": "全部部门"},
               {"tag": "部门", "value": "数字化管理部"},
               ...
            ]
        },
        "B06": {
            "qf_list": [...],
            "tags": [...]
        }
    }
    """
    from collections import defaultdict

    cabinet_map = {}
    # 用来存储: cabinet_name -> tag -> set_of_values
    cabinet_tag_dict = defaultdict(lambda: defaultdict(set))

    for it in items:
        item_name = it['name']
        item_key = it['key_']

        cabinet_name, qf_str = parse_cabinet_from_item(item_name, item_key)
        if not cabinet_name or not qf_str:
            continue  # 跳过无法解析到机柜名的

        # 初始化
        if cabinet_name not in cabinet_map:
            cabinet_map[cabinet_name] = {"qf_list": set(), "tags": []}

        # 加入 QF
        cabinet_map[cabinet_name]["qf_list"].add(qf_str)

        # 收集监控项的标签
        if "tags" in it and isinstance(it["tags"], list):
            for t in it["tags"]:
                tag_name = t.get("tag", "")
                tag_value = t.get("value", "")
                if tag_name:  # 不要空的 tag
                    cabinet_tag_dict[cabinet_name][tag_name].add(tag_value)

    # 将 set 转为 list，并生成最后的 tags
    for cab in cabinet_map:
        # QF 列表
        cabinet_map[cab]["qf_list"] = list(cabinet_map[cab]["qf_list"])

        # 构造 tags
        tags_list = []
        for tag_name, value_set in cabinet_tag_dict[cab].items():
            # 多个 value 时，分开创建多条 tag
            for single_value in sorted(value_set):
                tags_list.append({"tag": tag_name, "value": single_value})

        cabinet_map[cab]["tags"] = tags_list

    return cabinet_map


def create_calculated_item(auth_token, host_id, name, key_, formula, tags=None, units=""):
    """
    创建一个计算型（Calculated）监控项
    - 在 Zabbix 6.0+ 中, 公式放在 "params" 字段.
    - tags 以 [{"tag":"XXX","value":"YYY"}, ...] 形式传入
    """
    if tags is None:
        tags = []
    payload = {
        "name": name,
        "key_": key_,
        "hostid": host_id,
        "type": 15,  # 15 = Calculated
        "value_type": 0,  # numeric float
        "params": formula,
        "tags": tags,  # 关键: 监控项标签
        "units": units,
        "delay": "1m",
    }
    resp = zabbix_api_call("item.create", payload, auth_token=auth_token, request_id=99)
    if "result" in resp:
        print(f"[OK] 创建聚合监控项: {name} ({key_}), 公式={formula}, tags={tags}")
    else:
        print(f"[ERR] 创建监控项失败: {name} ({key_}), 错误信息: {resp}")


def create_aggregate_items(cabinet_map, auth_token, host_id):
    """
    对每个机柜，根据 qf_list 求和功率与电流，并继承/合并原监控项标签
    """
    for cabinet_name, data in cabinet_map.items():
        qf_list = data["qf_list"]
        if not qf_list:
            continue

        # 合并后的标签
        merged_tags = data["tags"]

        # 求和公式
        #   last(//ActivePower[1qf2]) + last(//ActivePower[2qf2]) ...
        power_formula_parts = [f'last(//ActivePower[{qf}])' for qf in qf_list]
        power_formula = " + ".join(power_formula_parts)

        current_formula_parts = [f'last(//PhaseCurrent[{qf}])' for qf in qf_list]
        current_formula = " + ".join(current_formula_parts)

        # 监控项 name/key
        power_item_name = f"{cabinet_name}机柜空开总功率"
        power_item_key = f"CabinetTotalPower[{cabinet_name}]"
        current_item_name = f"{cabinet_name}机柜空开总电流"
        current_item_key = f"CabinetTotalCurrent[{cabinet_name}]"

        # 创建功率监控项 (kW)
        create_calculated_item(
            auth_token=auth_token,
            host_id=host_id,
            name=power_item_name,
            key_=power_item_key,
            formula=power_formula,
            tags=merged_tags,  # 同步标签
            units="kW"
        )
        # 创建电流监控项 (A)
        create_calculated_item(
            auth_token=auth_token,
            host_id=host_id,
            name=current_item_name,
            key_=current_item_key,
            formula=current_formula,
            tags=merged_tags,  # 同步标签
            units="A"
        )


def main():
    # 1) 登录 Zabbix
    auth_token = get_zabbix_auth_token()
    print("成功登录 Zabbix，获取 token:", auth_token)

    # 2) 获取目标主机 hostid
    host_id = get_host_id_by_name(auth_token, ZABBIX_HOST_NAME)
    print(f"主机 {ZABBIX_HOST_NAME} 的 hostid 为: {host_id}")

    # 3) 获取该主机下的所有监控项（含标签）
    items = fetch_pdu_items(auth_token, host_id)
    print(f"共获取到 {len(items)} 个监控项")

    # 4) 分组：解析机柜 & 收集标签
    cabinet_map = group_items_by_cabinet(items)
    print("解析出的机柜信息：")
    for cab, info in cabinet_map.items():
        print(f"  {cab} -> QFs={info['qf_list']}, Tags={info['tags']}")

    # 5) 创建聚合监控项，并同步标签
    create_aggregate_items(cabinet_map, auth_token, host_id)


if __name__ == "__main__":
    main()
