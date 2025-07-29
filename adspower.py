import requests
import time

# ========== 请根据实际情况修改以下常量 ==========

# AdsPower Local API 基础地址
API_BASE_URL = "http://127.0.0.1:59797"

# 假设我们不知道分组ID，只知道分组名称，需要先查一下
SOURCE_GROUP_NAME = "chatgpt1"   # 需要复制的源分组名
TARGET_GROUP_NAME = "待处理"       # 目标分组名

# 如果需要设置 API-Key 或鉴权参数，请在此配置
HEADERS = {
    "Content-Type": "application/json"
    # "X-API-KEY": "xxxxxxx"  # 如果需要可以加上
}


def get_group_list():
    """
    调用 /api/v1/group/list 接口，获取所有分组信息
    """
    url = f"{API_BASE_URL}/api/v1/group/list"
    params = {
        "page": 1,
        "page_size": 2000  # 尽量拉取多一点
    }
    try:
        resp = requests.get(url, params=params, headers=HEADERS, timeout=30)
        data = resp.json()
        if data.get("code") == 0:
            return data["data"]["list"]
        else:
            print(f"获取分组列表失败，错误信息: {data.get('msg')}")
            return []
    except Exception as e:
        print(f"请求 {url} 异常: {str(e)}")
        return []
    finally:
        # 无论成功或失败，最后都等待 1 秒，避免超频
        time.sleep(1)


def get_group_id_by_name(name):
    """
    从分组列表里，查找 group_name = name 的分组，并返回它的 group_id
    如果找不到，返回 None
    """
    groups = get_group_list()  # 这里面已经自带sleep
    for g in groups:
        if g.get("group_name") == name:
            return g.get("group_id")
    return None


def get_user_list_by_group(group_id):
    """
    调用 /api/v1/user/list 接口，获取指定分组下的环境简要信息
    """
    url = f"{API_BASE_URL}/api/v1/user/list"
    params = {
        "group_id": group_id,
        "page": 1,
        "page_size": 100  # 根据需要可调大一点
    }
    try:
        resp = requests.get(url, params=params, headers=HEADERS, timeout=30)
        data = resp.json()
        if data.get("code") == 0:
            return data["data"]["list"]
        else:
            print(f"获取分组 {group_id} 下环境列表失败，错误信息: {data.get('msg')}")
            return []
    except Exception as e:
        print(f"请求 {url} 异常: {str(e)}")
        return []
    finally:
        time.sleep(1)


def get_user_detail(user_id):
    """
    调用 /api/v1/user/info 接口，获取某个环境的详细信息（包括 fingerprint_config）。
    如果你的版本接口不同，需要自行修改这里。
    """
    url = f"{API_BASE_URL}/api/v1/user/info"
    params = {
        "user_id": user_id
    }
    try:
        resp = requests.get(url, params=params, headers=HEADERS, timeout=30)
        data = resp.json()
        if data.get("code") == 0:
            return data["data"]
        else:
            print(f"获取环境 {user_id} 详情失败，错误信息: {data.get('msg')}")
            return None
    except Exception as e:
        print(f"请求 {url} 异常: {str(e)}")
        return None
    finally:
        time.sleep(1)


def create_user(env_info):
    """
    调用 /api/v1/user/create 接口，新建一个环境
    只要把需要的字段按官方文档放进来即可
    """
    url = f"{API_BASE_URL}/api/v1/user/create"
    try:
        resp = requests.post(url, json=env_info, headers=HEADERS, timeout=30)
        data = resp.json()
        return data
    except Exception as e:
        print(f"请求 {url} 异常: {str(e)}")
        return {"code": -1, "msg": str(e)}
    finally:
        time.sleep(1)


def main():
    # 1. 根据分组名称获取 group_id
    source_group_id = get_group_id_by_name(SOURCE_GROUP_NAME)
    target_group_id = get_group_id_by_name(TARGET_GROUP_NAME)

    if not source_group_id:
        print(f"未找到名为【{SOURCE_GROUP_NAME}】的分组，脚本退出。")
        return
    if not target_group_id:
        print(f"未找到名为【{TARGET_GROUP_NAME}】的分组，脚本退出。")
        return

    print(f"源分组【{SOURCE_GROUP_NAME}】ID = {source_group_id}")
    print(f"目标分组【{TARGET_GROUP_NAME}】ID = {target_group_id}")

    # 2. 获取源分组下所有环境
    user_list = get_user_list_by_group(source_group_id)
    if not user_list:
        print(f"分组【{SOURCE_GROUP_NAME}】下没有任何环境，脚本结束。")
        return

    # 3. 遍历这些环境，获取详情 -> 修改分辨率 -> 创建到目标分组
    for user_item in user_list:
        user_id = user_item.get("user_id")
        if not user_id:
            continue

        detail = get_user_detail(user_id)
        if not detail:
            continue

        # 读取指纹配置中的分辨率
        fp_config = detail.get("fingerprint_config", {})
        old_resolution = fp_config.get("resolution", "")  # 例如 "1920x1080"

        # 修改分辨率宽高 +1
        if "x" in old_resolution:
            try:
                width_str, height_str = old_resolution.split("x")
                new_width = int(width_str) + 1
                new_height = int(height_str) + 1
                new_resolution = f"{new_width}x{new_height}"
            except:
                new_resolution = old_resolution  # 如果解析失败，就不动
        else:
            new_resolution = old_resolution  # 如果没有"x"，也不处理

        fp_config["resolution"] = new_resolution

        # 4. 新建环境时的请求体
        new_env_body = {
            "name": detail.get("name", ""),
            "domain_name": detail.get("domain_name", ""),
            "group_id": target_group_id,      # 放到“待处理”分组
            "username": detail.get("username", ""),
            "password": detail.get("password", ""),
            "cookie": detail.get("cookie", ""),  # 如果原环境有配置 Cookie
            "user_proxy_config": detail.get("user_proxy_config", {}),
            # 如果原环境是用 "proxyid" 而不是 "user_proxy_config"，则可以这样：
            # "proxyid": detail.get("proxyid", ""),
            "fingerprint_config": fp_config
        }

        # 5. 调用创建接口
        result = create_user(new_env_body)
        if result.get("code") == 0:
            new_id = result["data"].get("id")
            print(f"成功复制环境 {user_id} => 新环境 {new_id}，分辨率: {old_resolution} -> {new_resolution}")
        else:
            print(f"复制环境 {user_id} 失败，错误信息: {result.get('msg')}")

if __name__ == "__main__":
    main()