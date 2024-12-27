import requests

# Zabbix 服务器的 API 端点
zabbix_url = 'http://10.20.120.239/api_jsonrpc.php'
# Zabbix 用户名和密码
zabbix_user = 'Admin'
zabbix_password = 'M3rxQQzJr2iNe!2rkSrf'

# 准备登录数据
login_data = {
    "jsonrpc": "2.0",
    "method": "user.login",
    "params": {
        "user": zabbix_user,
        "password": zabbix_password
    },
    "id": 1,
    "auth": None
}

# 发送登录请求
response = requests.post(zabbix_url, json=login_data)
print(response.text)
auth_token = response.json().get("result")

if not auth_token:
    print("登录失败，请检查你的用户名和密码")
else:
    # 要删除的触发器ID列表
    trigger_ids = [
        219091, 219106, 219102, 234271, 234272, 234273, 234291, 219048, 219057, 219065, 219067,
        219066, 219076, 219075, 219080, 219090, 219092, 219103, 219104, 219105, 219097, 219098,
        219099, 219100, 219101, 219069, 219079, 219068, 219070, 219071, 219072, 219073, 219074,
        219077, 219078, 219082, 219083, 219084, 219045, 219046, 219047, 219086, 219088, 219089,
        219093, 219049, 219050, 219051, 219052, 219053, 219054, 219055, 219056, 219058, 219059,
        219062, 219063, 219060, 219061, 219064, 219085, 219094, 219095, 219096, 219087
    ]

    # 删除触发器
    for trigger_id in trigger_ids:
        delete_data = {
            "jsonrpc": "2.0",
            "method": "trigger.delete",
            "params": [trigger_id],
            "auth": auth_token,
            "id": 1
        }
        response = requests.post(zabbix_url, json=delete_data)
        result = response.json()
        if "error" in result:
            print(f"Error deleting trigger ID {trigger_id}: {result['error']}")
        else:
            print(f"Deleted trigger ID {trigger_id}")

    print("所有触发器删除操作尝试完成。")
