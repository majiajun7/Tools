import requests
from bs4 import BeautifulSoup
import sys
import json
import os

# 指定目录路径
specified_directory = "/etc/zabbix/python_scripts"  # 修改为您的目录路径

# 确保指定的目录存在，如果不存在则创建
os.makedirs(specified_directory, exist_ok=True)

# 定义存储活跃告警的文件名，并与指定目录结合
active_alarms_file = os.path.join(specified_directory, "active_alarms.json")

# 检查是否提供了足够的参数
if len(sys.argv) < 3:
    print("Usage: bms.py [HTML_PAGE_URL] [ALERT_API_URL]")
    sys.exit(1)

# 从命令行参数获取HTML页面的URL和告警推送接口的URL
html_page_url = sys.argv[1]
alert_api_url = sys.argv[2]

# 发送请求并获取HTML页面内容
response = requests.get(html_page_url)
html_content = response.content.decode('utf-8')

# 解析HTML内容以获取报警/事件内容
soup = BeautifulSoup(html_content, 'html.parser')
alarm_rows = soup.find_all('tr')[1:]  # 排除表头

# 读取当前活跃的告警
if os.path.exists(active_alarms_file):
    with open(active_alarms_file, 'r') as file:
        active_alarms = json.load(file)
else:
    active_alarms = {}

# 遍历每一行来提取报警信息
for row in alarm_rows:
    cells = row.find_all('td')
    if len(cells) >= 3:
        group_number = cells[0].get_text(strip=True)
        category = cells[1].get_text(strip=True)
        alarm_content = cells[2].get_text(strip=True)
        alarm_key = f"{group_number}-{category}"
        alert_title = f"电池盒：Group {group_number} {category} Alarm"

        if alarm_content and alarm_content != '无报警':
            # 构建要推送的告警数据
            alert_data = {
                "title": alert_title,
                "detail": alarm_content
            }

            # 发送告警信息到告警推送接口
            response = requests.post(alert_api_url, json=alert_data)
            if response.status_code == 200:
                print(f"Successfully sent alert: {alert_data}")
                # 将活跃告警添加到文件中
                active_alarms[alarm_key] = alert_title
            else:
                print(f"Failed to send alert: {alert_data}")

        elif alarm_content == '无报警' and alarm_key in active_alarms:
            # 如果检测到“无告警”，发送恢复通知
            resolved_data = {
                "title": active_alarms[alarm_key]
            }
            response = requests.post(alert_api_url, json=resolved_data)
            if response.status_code == 200:
                print(f"Successfully resolved alert: {resolved_data}")
                # 从活跃告警中移除该项
                del active_alarms[alarm_key]
            else:
                print(f"Failed to resolve alert: {resolved_data}")

# 将更新后的活跃告警状态保存回文件
with open(active_alarms_file, 'w') as file:
    json.dump(active_alarms, file)
