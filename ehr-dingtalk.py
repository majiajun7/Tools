#!/usr/bin/python3
# coding:utf-8
# zabbix钉钉报警

import requests
import json
import sys
import os
import time

headers = {'Content-Type': 'application/json;charset=utf-8'}
time=time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())


api_url = "https://oapi.dingtalk.com/robot/send?access_token=f37ecda8ae88ed82d37c06c68fee53ffe4266f5578bcd3f919bb58ff9a1208d2"
#说明：这里改为自己创建的机器人的webhook的值


text_str = '''监控告警通知\n
主机名称： EHR服务-10.20.164.140\n
告警名称： /: Disk space is low (used > 95%)\n
告警级别： Disaster\n
告警时间： 2022.08.16 10:59:44\n
当前值： 97.52 %\n'''


def msg(text,user):
    json_text= {
     "msgtype": "markdown",
        "markdown": {
            "title":"zabbix monitor",
            "text": text
        },
        "at": {
            "atMobiles": [
                user
            ],
            "isAtAll": False
        }
    }

    r=requests.post(api_url,data=json.dumps(json_text),headers=headers).json()
    code = r["errcode"]
    print(code)

msg(text_str, "11111111111")
