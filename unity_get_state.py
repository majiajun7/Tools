#!/usr/bin/python3
# -*- coding: utf-8 -*-

import os
import time
import argparse
import sys
import json
import subprocess
import logging
import logging.handlers
import requests
import urllib3
#urllib3.disable_warnings()
#urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

from requests.packages.urllib3.exceptions import InsecureRequestWarning
requests.packages.urllib3.disable_warnings(InsecureRequestWarning)


# Create log-object
# LOG_FILENAME = "/tmp/unity_state.log"
unity_logger = logging.getLogger("unity_logger")
unity_logger.setLevel(logging.INFO)

# Set handler
# unity_handler = logging.handlers.RotatingFileHandler(LOG_FILENAME, maxBytes=1024*1024, backupCount=5)
unity_handler = logging.StreamHandler()
unity_formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')

# Set formatter for handler
unity_handler.setFormatter(unity_formatter)

# Add handler to log-object
unity_logger.addHandler(unity_handler)


def api_connect(api_user, api_password, api_ip, api_port):
	api_login_url = "https://{0}:{1}/api/types/loginSessionInfo".format(api_ip, api_port)
	session_unity = requests.Session()
	session_unity.auth = (api_user, api_password)
	session_unity.headers = {'X-EMC-REST-CLIENT': 'true', 'Content-type': 'application/json', 'Accept': 'application/json'}

	try:
		login = session_unity.get(api_login_url, verify=False)
	except Exception as oops:
		unity_logger.error("Connection Error Occurs: {0}".format(oops))
		sys.exit("50")

	if login.status_code != 200:
		unity_logger.error("Connection Return Code = {0}".format(login.status_code))
		sys.exit("60")
	elif login.text.find("isPasswordChangeRequired") >= 0: # If i can find string "isPasswordChangeRequired" therefore login is successful
		session_unity.headers['EMC-CSRF-TOKEN'] = login.headers['EMC-CSRF-TOKEN']
		unity_logger.info("Connection established")
		return session_unity
	else:
		unity_logger.error("Login Something went wrong")
		sys.exit("70")



def api_logout(api_ip, session_unity):
	api_logout_url = "https://{0}/api/types/loginSessionInfo/action/logout".format(api_ip)
	session_unity.headers = {'Content-type': 'application/json', 'Accept': 'application/json'}

	try:
		logout = session_unity.post(api_logout_url, verify=False)
	except Exception as oops:
		unity_logger.error("Logout Error Occurs: {0}".format(oops))
		sys.exit("150")

	if logout.status_code != 200:
		unity_logger.error("Logout status = {0}".format(logout.status_code))
		sys.exit("160")
	elif logout.text.find("Logout successful") >= 0:
		unity_logger.info("Logout successful")
	else:
		unity_logger.error("Logout Something went wrong")
		sys.exit("170")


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



def discovering_resources(api_user, api_password, api_ip, api_port, storage_name, list_resources):
	api_session = api_connect(api_user, api_password, api_ip, api_port)

	xer = []
	try:
		for resource in list_resources:
			resource_url = "https://{0}:{1}/api/types/{2}/instances?fields=name".format(api_ip, api_port, resource)
			resource_info = api_session.get(resource_url, verify=False)
			resource_info = json.loads(resource_info.content.decode('utf8'))

			discovered_resource = []
			for one_object in resource_info['entries']:
				if ['lun', 'pool'].count(resource) == 1:
					one_object_list = {}
					one_object_list["{#ID}"] = one_object['content']['id']
					one_object_list["{#NAME}"] = one_object['content']['name'].replace(' ', '_')
					discovered_resource.append(one_object_list)
				else:
					one_object_list = {}
					one_object_list["{#ID}"] = one_object['content']['id']
					discovered_resource.append(one_object_list)
			converted_resource = convert_to_zabbix_json(discovered_resource)
			timestampnow = int(time.time())
			xer.append("%s %s %s %s" % (storage_name, resource, timestampnow, converted_resource))
	except Exception as oops:
		unity_logger.error("Error occurs in discovering")
		sys.exit("1000")

	api_session_logout = api_logout(api_ip, api_session)
	return send_data_to_zabbix(xer, storage_name)



def get_status(api_user, api_password, api_ip, api_port, storage_name):
	api_session = api_connect(api_user, api_password, api_ip, api_port)

	state_resources = []
	timestampnow = int(time.time())

	try:
		# 系统健康状态指标
		system_url = 'https://%s/api/instances/system/0?fields=health' % api_ip
		system_info = api_session.get(system_url)
		system_info = system_info.json()
		system_status = system_info['content']['health']['value']
		state_resources.append("%s %s %s %s" % (storage_name, "systemHealthStatus", timestampnow, system_status))

		# 获取pool容量指标，取第一个pool的数据
		pool_url = 'https://%s/api/types/pool/instances?fields=sizeTotal,sizeUsed' % api_ip
		pool_info = api_session.get(pool_url)
		pool_info = pool_info.json()
		size_total = pool_info['entries'][0]['content']['sizeTotal']
		size_used = pool_info['entries'][0]['content']['sizeUsed']
		state_resources.append("%s %s %s %s" % (storage_name, "sizeTotal", timestampnow, size_total))
		state_resources.append("%s %s %s %s" % (storage_name, "sizeUse", timestampnow, size_used))

		# 获取lun性能指标
		metrics_post_url = 'https://%s/api/types/metricRealTimeQuery/instances?compact=true&visibility=Engineering' % api_ip
		metrics_post_body = {
			"interval": 5,
			"paths": [
				"kpi.lun.sv_3.sp.spa.readBandwidth",
				"kpi.lun.sv_3.sp.spb.readBandwidth",
				"kpi.lun.sv_3.sp.spa.writeBandwidth",
				"kpi.lun.sv_3.sp.spb.writeBandwidth",
				"kpi.lun.sv_3.sp.spa.readIOPS",
				"kpi.lun.sv_3.sp.spb.readIOPS",
				"kpi.lun.sv_3.sp.spa.writeIOPS",
				"kpi.lun.sv_3.sp.spb.writeIOPS",
				"kpi.lun.sv_3.sp.spa.responseTime",
				"kpi.lun.sv_3.sp.spb.responseTime"
			]
		}
		metrics_post_body = json.dumps(metrics_post_body)
		metrics_post_info = api_session.post(metrics_post_url, metrics_post_body)
		metrics_post_info = metrics_post_info.json()
		query_id = metrics_post_info['content']['id']

		time.sleep(5)

		metrics_get_url = 'https://%s/api/types/metricQueryResult/instances?filter=queryId in (%d)&fields=path,timestamp,values&per_page=2000&compact=true&visibility=Engineering' % (api_ip, query_id)
		metrics_get_info = api_session.get(metrics_get_url)
		metrics_get_info = metrics_get_info.json()
		read_bandwidth = float(metrics_get_info['entries'][0]['content']['values']['sv_3']['spa']) + float(metrics_get_info['entries'][1]['content']['values']['sv_3']['spb'])
		write_bandwidth = float(metrics_get_info['entries'][2]['content']['values']['sv_3']['spa']) + float(metrics_get_info['entries'][3]['content']['values']['sv_3']['spb'])
		read_iops = float(metrics_get_info['entries'][4]['content']['values']['sv_3']['spa']) + float(metrics_get_info['entries'][5]['content']['values']['sv_3']['spb'])
		write_iops = float(metrics_get_info['entries'][6]['content']['values']['sv_3']['spa']) + float(metrics_get_info['entries'][7]['content']['values']['sv_3']['spb'])
		responseLatency = float(metrics_get_info['entries'][8]['content']['values']['sv_3']['spa']) + float(metrics_get_info['entries'][9]['content']['values']['sv_3']['spb'])
		state_resources.append("%s %s %s %s" % (storage_name, "readBandwidth", timestampnow, read_bandwidth))
		state_resources.append("%s %s %s %s" % (storage_name, "writeBandwidth", timestampnow, write_bandwidth))
		state_resources.append("%s %s %s %s" % (storage_name, "readIOPS", timestampnow, read_iops))
		state_resources.append("%s %s %s %s" % (storage_name, "writeIOPS", timestampnow, write_iops))
		state_resources.append("%s %s %s %s" % (storage_name, "responseLatency", timestampnow, responseLatency))



	except Exception as oops:
		unity_logger.error("Error occured in get state")
		sys.exit("1000")

	api_session_logout = api_logout(api_ip, api_session)
	return send_data_to_zabbix(state_resources, storage_name)



def main():
	# Parsing arguments
	unity_parser = argparse.ArgumentParser()
	unity_parser.add_argument('--api_ip', action="store", help="Where to connect", required=True)
	unity_parser.add_argument('--api_port', action="store", required=True)
	unity_parser.add_argument('--api_user', action="store", required=True)
	unity_parser.add_argument('--api_password', action="store", required=True)
	unity_parser.add_argument('--storage_name', action="store", required=True)

	group = unity_parser.add_mutually_exclusive_group(required=True)
	group.add_argument('--status', action='store_true')
	arguments = unity_parser.parse_args()


	if arguments.status:
		result_status = get_status(arguments.api_user, arguments.api_password, arguments.api_ip, arguments.api_port, arguments.storage_name)
		print (result_status)

if __name__ == "__main__":
	main()