#!/usr/bin/python3.11
import base64

import requests
import argparse
import os
import subprocess
import time

import rsa

# 处理https警告
requests.packages.urllib3.disable_warnings()

def send_data_to_zabbix(zabbix_data, zabbix_host_name):
        sender_command = "/usr/bin/zabbix_sender"
        config_path = "/etc/zabbix/zabbix_agentd.conf"
        time_of_create_file = int(time.time())
        temp_file = "/tmp/{0}_{1}.tmp".format(zabbix_host_name, time_of_create_file)

        with open(temp_file, "w") as f:
                f.write("")
                f.write("\n".join(zabbix_data))

        send_code = subprocess.call([sender_command, "-vv", "-c", config_path, "-s", zabbix_host_name, "-T", "-i", temp_file], stdout = subprocess.PIPE, stderr = subprocess.PIPE)
        os.remove(temp_file)
        return send_code


def vinchin_login(arg):
    # 设置API的URL
    api_url = "https://%s/api/" % arg.api_url

    public_key_pem = '''-----BEGIN PUBLIC KEY-----
    MIGfMA0GCSqGSIb3DQEBAQUAA4GNADCBiQKBgQCq/O2gNw8H3RNTCfJlXYWTPX3JmTeKoPr6lCaHpEBgBg9FTt7Ftu+zYVaPtBLtPVYpxXzHdnjrkFThCuI30TZnh23RbU92Ap67IV6V0DqL3gQRPVsEgRCeH7Uwsvt5/YFZTgUT/V+hW5+Hq6fjMf8ghaAFDro/vHElH2FAevLy0wIDAQAB
    -----END PUBLIC KEY-----'''

    public_key = rsa.PublicKey.load_pkcs1_openssl_pem(public_key_pem.encode())

    encrypted_username = rsa.encrypt(arg.api_username.encode(), public_key)
    encrypted_password = rsa.encrypt(arg.api_password.encode(), public_key)

    encrypted_username_base64 = base64.b64encode(encrypted_username).decode('utf-8')
    encrypted_password_base64 = base64.b64encode(encrypted_password).decode('utf-8')

    # 设置要发送的数据
    data = {
        "m": "4",
        "f": "login",
        "p": '{"username":"%s","password":"%s","remember":false}' % (encrypted_username_base64, encrypted_password_base64)
    }

    # 发送POST请求
    response = requests.post(api_url, data=data, verify=False)

    return response.cookies['BackupSystem']


def process_monitor_data(arg):
    # 设置API的URL
    api_url = "https://%s/api/" % arg.api_url

    # 设置要发送的数据
    data = {
        "m": "11",
        "f": "getSurveyNoticeInfo"
    }

    # 设置自定义请求头
    headers = {
        "Origin": "https://%s" % arg.api_url
    }

    # 设置Cookies
    cookies = {
        "BackupSystem": vinchin_login(arg),
    }
    try:
        # 发送POST请求
        response = requests.post(api_url, data=data, headers=headers, cookies=cookies, verify=False)

    except Exception as e:
        print("Exception when calling VinchinApi: %s\n" % e)
        return 1

    monitor_resources = []

    task_warning_alerts_count = response.json()["alarm"]["task"]["warn"]
    task_error_alerts_count = response.json()["alarm"]["task"]["error"]
    system_warning_alerts_count = response.json()["alarm"]["system"]["warn"]
    system_error_alerts_count = response.json()["alarm"]["system"]["error"]

    monitor_resources.append("%s %s %s %s" % (arg.zabbix_host_name, "task.warning.alerts.count", int(time.time()), task_warning_alerts_count))
    monitor_resources.append("%s %s %s %s" % (arg.zabbix_host_name, "task.error.alerts.count", int(time.time()), task_error_alerts_count))
    monitor_resources.append("%s %s %s %s" % (arg.zabbix_host_name, "system.warning.alerts.count", int(time.time()), system_warning_alerts_count))
    monitor_resources.append("%s %s %s %s" % (arg.zabbix_host_name, "system.error.alerts.count", int(time.time()), system_error_alerts_count))

    return send_data_to_zabbix(monitor_resources, arg.zabbix_host_name)



if __name__ == '__main__':
    vinchin_parser = argparse.ArgumentParser()
    vinchin_parser.add_argument('--api_url', action="store", required=True)
    vinchin_parser.add_argument('--api_username', action="store", required=True)
    vinchin_parser.add_argument('--api_password', action="store", required=True)
    vinchin_parser.add_argument('--zabbix_host_name', action="store", required=True)
    arguments = vinchin_parser.parse_args()

    print(process_monitor_data(arguments))
