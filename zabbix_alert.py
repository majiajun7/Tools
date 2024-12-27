#!/usr/bin/python3
# coding:utf-8
# zabbix钉钉报警
import datetime
import json
import os
import requests
import sys

webhook = ["https://oapi.dingtalk.com/robot/send?access_token=57bd824592da20162eaf829d924f78a6f450bb273ed1cc4b0d5a87d92e4b490f", "https://oapi.dingtalk.com/robot/send?access_token=08081a996df7edee5b5b818f3a4bc9fef0054f10100d6e879a87ef463db57292"]
user = sys.argv[1]
text = sys.argv[2] + "\n" + sys.argv[3]
data = {
    "msgtype": "text",
    "text": {
        "content": text
    },
    "isAtAll": False
    }
headers = {'Content-Type': 'application/json'}
for url in webhook:
    x = requests.post(url=url, data=json.dumps(data), headers=headers)
    if os.path.exists("/tmp/dingtalk_cloud_operation.log"):
        f = open("/tmp/dingtalk_cloud_operation.log", "a+")
    else:
        f = open("/tmp/dingtalk_cloud_operation.log", "w+")
    f.write("\n" + "--" * 30)
    if x.json()["errcode"] == 0:
        f.write("\n" + str(datetime.datetime.now()) + " " + str(user) + " " + "发送成功" + "\n" + str(text))
        f.close()
    else:
        f.write("\n" + str(datetime.datetime.now()) + " " + str(user) + " " + "发送失败" + "\n" + str(text))
        f.close()
