#!/usr/bin/python3
# -*- coding: utf-8 -*-

import os
import time
import argparse
import sys
import json
import subprocess
import logging.handlers
import requests
import datetime
from requests_ntlm import HttpNtlmAuth


# Create log-object
LOG_FILENAME = "/tmp/citrix_state.log"
citrix_logger = logging.getLogger("citrix_logger")
citrix_logger.setLevel(logging.INFO)

# Set handler
citrix_handler = logging.handlers.RotatingFileHandler(LOG_FILENAME, maxBytes=1024*1024, backupCount=5)
# citrix_handler = logging.StreamHandler()
citrix_formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')

# Set formatter for handler
citrix_handler.setFormatter(citrix_formatter)

# Add handler to log-object
citrix_logger.addHandler(citrix_handler)


def api_connect(api_user, api_password, api_ip):
	api_login_url = "http://{0}/Citrix/Monitor/OData/v1/data/?$format=json".format(api_ip)
	session_citrix = requests.Session()
	session_citrix.auth = HttpNtlmAuth(api_user, api_password)

	try:
		login = session_citrix.get(api_login_url, verify=False)
	except Exception as oops:
		citrix_logger.error("Connection Error Occurs: {0}".format(oops))
		sys.exit("50")

	if login.status_code != 200:
		citrix_logger.error("Connection Return Code = {0}".format(login.status_code))
		sys.exit("60")
	elif login.text.find("Connections") >= 0:
		citrix_logger.info("Connection established")
		return session_citrix
	else:
		citrix_logger.error("Login Something went wrong")
		sys.exit("70")


# def api_logout(api_ip, session_citrix):
# 	api_logout_url = "https://{0}/api/rest/logout".format(api_ip)
# 	# session_citrix.headers = {'Content-type': 'application/json', 'Accept': 'application/json'}
#
# 	try:
# 		logout = session_citrix.post(api_logout_url, verify=False)
# 	except Exception as oops:
# 		citrix_logger.error("Logout Error Occurs: {0}".format(oops))
# 		sys.exit("150")
#
# 	if logout.status_code != 204:
# 		citrix_logger.error("Logout status = {0}".format(logout.status_code))
# 		sys.exit("160")
# 	elif logout.status_code == 204:
# 		citrix_logger.info("Logout successful")
# 	else:
# 		citrix_logger.error("Logout Something went wrong")
# 		sys.exit("170")


def convert_to_zabbix_json(data):
		output = json.dumps({"data": data}, indent = None, separators = (',',': '))
		return output



def send_data_to_zabbix(zabbix_data, storage_name):
		sender_command = "/usr/bin/zabbix_sender"
		config_path = "/etc/zabbix/zabbix_agentd.conf"
		time_of_create_file = int(time.time())
		temp_file = "/tmp/{0}_{1}.tmp".format(storage_name, time_of_create_file)

		with open(temp_file, "w") as f:
				f.write("")
				f.write("\n".join(zabbix_data))

		send_code = subprocess.call([sender_command, "-vv", "-c", config_path, "-s", storage_name, "-T", "-i", temp_file], stdout = subprocess.PIPE, stderr = subprocess.PIPE)
		os.remove(temp_file)
		return send_code


def get_status(api_user, api_password, api_ip, zabbix_host_name, list_resources):
	api_session = api_connect(api_user, api_password, api_ip)

	state_resources = []
	try:
		for resource in list_resources:
			if ['ConnectionFailureLogs'].count(resource) == 1:
				# 获取当前时间
				current_time = datetime.datetime.utcnow()

				# 获取过去60分钟的时间点
				past_time = current_time - datetime.timedelta(minutes=60)

				# 将时间点转换为 OData 格式的字符串
				odata_time_format = "%Y-%m-%dT%H:%M:%SZ"
				past_time_str = past_time.strftime(odata_time_format)

				# 拼接url，使用筛选条件获取过去60分钟的数据
				resource_url = "http://{0}/Citrix/Monitor/OData/v1/data/{1}/?$format=json&$filter=CreatedDate ge datetime'{2}'".format(api_ip, resource, past_time_str)

			else:
				resource_url = "http://{0}/Citrix/Monitor/OData/v1/data/{1}/?$format=json".format(api_ip, resource)

			# Get info about one resource
			resource_info = api_session.get(resource_url, verify=False)
			resource_info = json.loads(resource_info.content.decode('utf8'))['value']
			timestampnow = int(time.time())

			if ['Sessions'].count(resource) == 1:
				# len(session.get(SERVICE_URL).json()['value'])
				i = 0
				for session in resource_info:
					if session['ConnectionState'] == 5:
						i += 1
				state_resources.append("%s %s %s %s" % (zabbix_host_name, 'connectedSession', timestampnow, i))
			elif ['Machines'].count(resource) == 1:
				i = 0
				for machine in resource_info:
					if machine['FaultState'] != 1:
						i += 1
				state_resources.append("%s %s %s %s" % (zabbix_host_name, 'failureComputer.count', timestampnow, i))
			elif ['ConnectionFailureLogs'].count(resource) == 1:
				state_resources.append("%s %s %s %s" % (zabbix_host_name, 'failureConnection.count', timestampnow, len(resource_info)))

	except Exception as oops:
		citrix_logger.error("Error occured in get state")
		sys.exit("1000")

	# api_session_logout = api_logout(api_ip, api_session)
	return send_data_to_zabbix(state_resources, zabbix_host_name)




def main():
	# Parsing arguments
	citrix_parser = argparse.ArgumentParser()
	citrix_parser.add_argument('--api_ip', action="store", help="Where to connect", required=True)
	citrix_parser.add_argument('--api_user', action="store", required=True)
	citrix_parser.add_argument('--api_password', action="store", required=True)
	citrix_parser.add_argument('--zabbix_host_name', action="store", required=True)

	# 新建互斥组，命令行传参时组内的参数只能二选一
	group = citrix_parser.add_mutually_exclusive_group(required=True)
	group.add_argument('--status', action='store_true')
	arguments = citrix_parser.parse_args()

	list_resources = ['Sessions', 'Machines', 'ConnectionFailureLogs']

	if arguments.status:
		result_status = get_status(arguments.api_user, arguments.api_password, arguments.api_ip, arguments.zabbix_host_name, list_resources)
		print (result_status)

if __name__ == "__main__":
	main()

