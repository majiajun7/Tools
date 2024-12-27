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
# LOG_FILENAME = "/tmp/powerstore_state.log"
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
	# api_login_url = "https://{0}:{1}/api/types/loginSessionInfo".format(api_ip, api_port)
	api_login_url = "https://{0}:{1}/api/rest/login_session".format(api_ip, api_port)
	session_unity = requests.Session()
	session_unity.auth = (api_user, api_password)
	# session_unity.headers = {'X-EMC-REST-CLIENT': 'true', 'Content-type': 'application/json', 'Accept': 'application/json'}
	# session_unity.headers = {'Content-type': 'application/json', 'Accept': 'application/json'}

	try:
		login = session_unity.get(api_login_url, verify=False)
	except Exception as oops:
		unity_logger.error("Connection Error Occurs: {0}".format(oops))
		sys.exit("50")

	if login.status_code != 200:
		unity_logger.error("Connection Return Code = {0}".format(login.status_code))
		sys.exit("60")
	# elif login.text.find("isPasswordChangeRequired") >= 0: # If i can find string "isPasswordChangeRequired" therefore login is successful
	elif login.text.find("id") >= 0:
		session_unity.headers['DELL-EMC-TOKEN'] = login.headers['DELL-EMC-TOKEN']
		unity_logger.info("Connection established")
		return session_unity
	else:
		unity_logger.error("Login Something went wrong")
		sys.exit("70")



def api_logout(api_ip, session_unity):
	api_logout_url = "https://{0}/api/rest/logout".format(api_ip)
	# session_unity.headers = {'Content-type': 'application/json', 'Accept': 'application/json'}

	try:
		logout = session_unity.post(api_logout_url, verify=False)
	except Exception as oops:
		unity_logger.error("Logout Error Occurs: {0}".format(oops))
		sys.exit("150")

	if logout.status_code != 204:
		unity_logger.error("Logout status = {0}".format(logout.status_code))
		sys.exit("160")
	elif logout.status_code == 204:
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
			resource_url = "https://{0}:{1}/api/rest/{2}?select=*&type=eq.Primary".format(api_ip, api_port, resource)
			resource_info = api_session.get(resource_url, verify=False)
			resource_info = json.loads(resource_info.content.decode('utf8'))

			discovered_resource = []
			for one_object in resource_info:

				# if ['lun', 'pool'].count(resource) == 1:
				one_object_list = {}
				one_object_list["{#ID}"] = one_object['id']
				one_object_list["{#NAME}"] = one_object['name'].replace(' ', '_')
				discovered_resource.append(one_object_list)
				# else:
				# 	one_object_list = {}
				# 	one_object_list["{#ID}"] = one_object['content']['id']
				# 	discovered_resource.append(one_object_list)
			converted_resource = convert_to_zabbix_json(discovered_resource)
			timestampnow = int(time.time())
			xer.append("%s %s %s %s" % (storage_name, resource, timestampnow, converted_resource))
	except Exception as oops:
		unity_logger.error("Error occurs in discovering")
		sys.exit("1000")

	api_session_logout = api_logout(api_ip, api_session)
	return send_data_to_zabbix(xer, storage_name)



def get_status_resources(api_user, api_password, api_ip, api_port, storage_name, list_resources):
	api_session = api_connect(api_user, api_password, api_ip, api_port)

	state_resources = [] # This list will persist state of resources (pool, lun, fcPort, battery, diks, ...) on zabbix format
	try:
		for resource in list_resources:
			# Create different URI for different resources
			# if ['pool'].count(resource) == 1:
			# 	resource_url = "https://{0}:{1}/api/types/{2}/instances?fields=name,health,sizeTotal,sizeUsed,sizeSubscribed".format(api_ip, api_port, resource)
			# elif ['lun'].count(resource) == 1:
			# 	resource_url = "https://{0}:{1}/api/types/{2}/instances?fields=name,health,sizeTotal,sizeAllocated".format(api_ip, api_port, resource)
			# else:
			resource_url = "https://{0}:{1}/api/rest/{2}?select=*&type=eq.Primary".format(api_ip, api_port, resource)

			# Get info about one resource
			resource_info = api_session.get(resource_url, verify=False)
			resource_info = json.loads(resource_info.content.decode('utf8'))
			timestampnow = int(time.time())

			# if ['ethernetPort', 'fcPort', 'sasPort'].count(resource) == 1:
			# 	for one_object in resource_info['entries']:
			# 		key_health = "health.{0}.[{1}]".format(resource, one_object['content']['id'].replace(' ', '_'))
			# 		key_status = "link.{0}.[{1}]".format(resource, one_object['content']['id'].replace(' ', '_'))
			# 		state_resources.append("%s %s %s %s" % (storage_name, key_health, timestampnow, one_object['content']['health']['value']))
			#
			# 		# Get state of interfaces from description
			# 		descriptionIds = str(one_object['content']['health']['descriptionIds'][0]) # Convert description to string
			# 		if descriptionIds.find("LINK_UP") >= 0: # From description i can known, link is up or link is down
			# 			link_status = 10
			# 		elif descriptionIds.find("LINK_DOWN") >=0:
			# 			link_status = 11
			#
			# 		state_resources.append("%s %s %s %s" % (storage_name, key_status, timestampnow, link_status))
			#
			# elif ['lun'].count(resource) == 1:
			# 	for one_object in resource_info['entries']:
			# 		key_health = "health.{0}.[{1}]".format(resource, one_object['content']['name'].replace(' ', '_')) # Use lun name instead lun id on zabbix key
			# 		key_sizeTotal = "sizeTotal.{0}.[{1}]".format(resource, one_object['content']['name'].replace(' ', '_'))
			# 		key_sizeAllocated = "sizeAllocated.{0}.[{1}]".format(resource, one_object['content']['name'].replace(' ', '_'))
			#
			# 		state_resources.append("%s %s %s %s" % (storage_name, key_health, timestampnow, one_object['content']['health']['value']))
			# 		state_resources.append("%s %s %s %s" % (storage_name, key_sizeTotal, timestampnow, one_object['content']['sizeTotal']))
			# 		state_resources.append("%s %s %s %s" % (storage_name, key_sizeAllocated, timestampnow, one_object['content']['sizeAllocated']))
			# elif ['pool'].count(resource) == 1:
			# 	for one_object in resource_info['entries']:
			# 		key_health = "health.{0}.[{1}]".format(resource, one_object['content']['name'].replace(' ', '_')) # Use pull name instead lun id on zabbix key
			# 		key_sizeUsedBytes = "sizeUsedBytes.{0}.[{1}]".format(resource, one_object['content']['name'].replace(' ', '_'))
			# 		key_sizeTotalBytes = "sizeTotalBytes.{0}.[{1}]".format(resource, one_object['content']['name'].replace(' ', '_'))
			# 		key_sizeSubscribedBytes = "sizeSubscribedBytes.{0}.[{1}]".format(resource, one_object['content']['name'].replace(' ', '_'))
			#
			# 		state_resources.append("%s %s %s %s" % (storage_name, key_health, timestampnow, one_object['content']['health']['value']))
			# 		state_resources.append("%s %s %s %s" % (storage_name, key_sizeUsedBytes, timestampnow, one_object['content']['sizeUsed']))
			# 		state_resources.append("%s %s %s %s" % (storage_name, key_sizeTotalBytes, timestampnow, one_object['content']['sizeTotal']))
			# 		state_resources.append("%s %s %s %s" % (storage_name, key_sizeSubscribedBytes, timestampnow, one_object['content']['sizeSubscribed']))
			# else:
			if ['volume'].count(resource) == 1:
				for one_object in resource_info:
					# Get state of resources from description
					# descriptionIds = str(one_object['content']['health']['descriptionIds'][0]) # Convert description to string
				# if descriptionIds.find("ALRT_COMPONENT_OK") >= 0:
					# 	running_status = 8
					# elif descriptionIds.find("ALRT_DISK_SLOT_EMPTY") >= 0:
					# 	running_status = 6
					# else:
					# 	running_status = 5
					# 处理健康指标
					key_health = "health.{0}.[{1}]".format(resource, one_object['name'].replace(' ', '_'))
					state_resources.append("%s %s %s %s" % (storage_name, key_health, timestampnow, one_object['state']))

					key_sizeAllocated = "sizeAllocated.{0}.[{1}]".format(resource, one_object['name'].replace(' ', '_'))
					key_sizeTotal = "sizeTotal.{0}.[{1}]".format(resource, one_object['name'].replace(' ', '_'))
					key_writeLatency = "writeLatency.{0}.[{1}]".format(resource, one_object['name'].replace(' ', '_'))
					key_readLatency = "readLatency.{0}.[{1}]".format(resource, one_object['name'].replace(' ', '_'))
					key_writeBandwidth = "writeBandwidth.{0}.[{1}]".format(resource, one_object['name'].replace(' ', '_'))
					key_readBandwidth = "readBandwidth.{0}.[{1}]".format(resource, one_object['name'].replace(' ', '_'))
					key_writeIOPS = "writeIOPS.{0}.[{1}]".format(resource, one_object['name'].replace(' ', '_'))
					key_readIOPS = "readIOPS.{0}.[{1}]".format(resource, one_object['name'].replace(' ', '_'))


					# 获取处理性能指标
					metrics_url = 'https://%s/api/rest/metrics/generate' % api_ip
					metrics_list = ["space_metrics_by_volume", "performance_metrics_by_volume"]
					for metrics in metrics_list:
						metrics_request_body = {"entity": metrics,
												"entity_id": one_object['id']}
						metrics_request_body = json.dumps(metrics_request_body)
						metrics_info = api_session.post(metrics_url, metrics_request_body, verify=False)
						metrics_info = metrics_info.json()
						if 'space' in metrics:
							state_resources.append("%s %s %s %s" % (storage_name, key_sizeTotal, timestampnow, metrics_info[0]['logical_provisioned']))
							state_resources.append("%s %s %s %s" % (storage_name, key_sizeAllocated, timestampnow, metrics_info[0]['logical_used']))
						elif 'performance' in metrics:
							state_resources.append("%s %s %s %s" % (storage_name, key_writeLatency, timestampnow, metrics_info[0]['avg_write_latency']))
							state_resources.append("%s %s %s %s" % (storage_name, key_readLatency, timestampnow, metrics_info[0]['avg_read_latency']))
							state_resources.append("%s %s %s %s" % (storage_name, key_writeBandwidth, timestampnow, metrics_info[0]['avg_write_size']))
							state_resources.append("%s %s %s %s" % (storage_name, key_readBandwidth, timestampnow, metrics_info[0]['avg_read_size']))
							state_resources.append("%s %s %s %s" % (storage_name, key_writeIOPS, timestampnow, metrics_info[0]['write_iops']))
							state_resources.append("%s %s %s %s" % (storage_name, key_readIOPS, timestampnow, metrics_info[0]['read_iops']))



					# key_status = "running.{0}.[{1}]".format(resource, one_object['name'].replace(' ', '_'))



					# state_resources.append("%s %s %s %s" % (storage_name, key_status, timestampnow, running_status))
	except Exception as oops:
		unity_logger.error("Error occured in get state")
		sys.exit("1000")

	api_session_logout = api_logout(api_ip, api_session)
	return send_data_to_zabbix(state_resources, storage_name)


def get_status(api_user, api_password, api_ip, api_port, storage_name):
	api_session = api_connect(api_user, api_password, api_ip, api_port)

	state_resources = []

	timestampnow = int(time.time())

	try:
		alert_url = 'https://%s:%s/api/rest/alert?select=severity&state=eq.ACTIVE&is_acknowledged=eq.false&severity=neq.Info' % (api_ip, api_port)
		alert_info = api_session.get(alert_url)
		alert_info = alert_info.json()
		alert_count = 0
		for alert in alert_info:
			if alert['severity'] == 'Minor':
				alert_count += 1
			elif alert['severity'] == 'Major':
				alert_count += 1
			elif alert['severity'] == 'Critical':
				alert_count += 1

		state_resources.append("%s %s %s %s" % (storage_name, "systemHealthStatus", timestampnow, alert_count))

		# 获取性能指标
		performance_url = 'https://%s/api/rest/metrics/generate' % api_ip
		performance_list = ["space_metrics_by_cluster", "performance_metrics_by_cluster"]
		for performance in performance_list:
			performance_request_body = {"entity": performance,
									"entity_id": "0"}
			performance_request_body = json.dumps(performance_request_body)
			performance_info = api_session.post(performance_url, performance_request_body, verify=False)
			performance_info = performance_info.json()
			last_values = len(performance_info) - 1
			if 'space' in performance:
				state_resources.append(
					"%s %s %s %s" % (storage_name, 'sizeTotal', timestampnow, performance_info[last_values]['physical_total']))
				state_resources.append(
					"%s %s %s %s" % (storage_name, 'sizeUse', timestampnow, performance_info[last_values]['physical_used']))
			elif 'performance' in performance:
				state_resources.append(
					"%s %s %s %s" % (storage_name, 'writeLatency', timestampnow, performance_info[last_values]['avg_write_latency']))
				state_resources.append(
					"%s %s %s %s" % (storage_name, 'readLatency', timestampnow, performance_info[last_values]['avg_read_latency']))
				state_resources.append(
					"%s %s %s %s" % (storage_name, 'writeBandwidth', timestampnow, performance_info[last_values]['avg_write_size']))
				state_resources.append(
					"%s %s %s %s" % (storage_name, 'readBandwidth', timestampnow, performance_info[last_values]['avg_read_size']))
				state_resources.append(
					"%s %s %s %s" % (storage_name, 'writeIOPS', timestampnow, performance_info[last_values]['write_iops']))
				state_resources.append(
					"%s %s %s %s" % (storage_name, 'readIOPS', timestampnow, performance_info[last_values]['read_iops']))


	except Exception as oops:
		unity_logger.error("Error occured in get alert")
		sys.exit("1100")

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

	# 新建互斥组，命令行传参时组内的参数只能二选一
	group = unity_parser.add_mutually_exclusive_group(required=True)
	group.add_argument('--status', action='store_true')
	arguments = unity_parser.parse_args()

	if arguments.status:
		result_status = get_status(arguments.api_user, arguments.api_password, arguments.api_ip, arguments.api_port, arguments.storage_name)
		print(result_status)

if __name__ == "__main__":
	main()