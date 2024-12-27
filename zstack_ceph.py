#!/usr/bin/python3.11
import argparse
import os
import subprocess
import time
from datetime import datetime, timezone, timedelta
import xms_client
from xms_client.rest import ApiException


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


def process_monitor_data(arg):
    configuration = xms_client.configuration.Configuration()
    configuration.api_key['Xms-Auth-Token'] = arg.api_token
    configuration.api_key['token'] = arg.api_token
    configuration.host = "https://%s/v1" % arg.api_url

    # 创建一个表示东八区时区的对象
    tz = timezone(timedelta(hours=8))

    # 获取当前时间并转换到东八区时区
    now = datetime.now(tz)

    # 减去 1 秒
    time_minus_1_sec = now - timedelta(seconds=1)

    duration_begin = time_minus_1_sec.isoformat()
    duration_end = now.isoformat()


    monitor_resources = []

    try:
        api_instance = xms_client.ClusterApi(xms_client.ApiClient(configuration))
        api_response = api_instance.get_cluster_samples(duration_begin=duration_begin, duration_end=duration_end)

        read_iops = api_response.cluster_samples[-1].read_iops
        write_iops = api_response.cluster_samples[-1].write_iops
        read_bandwidth_kbyte = api_response.cluster_samples[-1].read_bandwidth_kbyte
        write_bandwidth_kbyte = api_response.cluster_samples[-1].write_bandwidth_kbyte
        read_latency_us = api_response.cluster_samples[-1].read_latency_us
        write_latency_us = api_response.cluster_samples[-1].write_latency_us

        api_instance = xms_client.AlertInfoGroupsApi(xms_client.ApiClient(configuration))
        level = 'critical,error'
        acked = False
        resolved = False
        api_response = api_instance.list_alert_info_groups(level=level, acked=acked, resolved=resolved)
        alert_num = len(api_response.alert_info_groups)
        print(api_response.alert_info_groups)


        monitor_resources.append("%s %s %s %s" % (arg.zabbix_host_name, "readIOPS", int(time.time()), read_iops))
        monitor_resources.append("%s %s %s %s" % (arg.zabbix_host_name, "writeIOPS", int(time.time()), write_iops))
        monitor_resources.append("%s %s %s %s" % (arg.zabbix_host_name, "readBandwidth", int(time.time()), read_bandwidth_kbyte))
        monitor_resources.append("%s %s %s %s" % (arg.zabbix_host_name, "writeBandwidth", int(time.time()), write_bandwidth_kbyte))
        monitor_resources.append("%s %s %s %s" % (arg.zabbix_host_name, "readLatency", int(time.time()), read_latency_us))
        monitor_resources.append("%s %s %s %s" % (arg.zabbix_host_name, "writeLatency", int(time.time()), write_latency_us))
        monitor_resources.append("%s %s %s %s" % (arg.zabbix_host_name, "systemHealthStatus", int(time.time()), alert_num))


    except ApiException as e:
        print("Exception when calling ClusterApi->get_cluster_samples: %s\n" % e)

    return send_data_to_zabbix(monitor_resources, arg.zabbix_host_name)



if __name__ == '__main__':
    ceph_parser = argparse.ArgumentParser()
    ceph_parser.add_argument('--api_url', action="store", required=True)
    ceph_parser.add_argument('--api_token', action="store", required=True)
    ceph_parser.add_argument('--zabbix_host_name', action="store", required=True)
    arguments = ceph_parser.parse_args()

    print(process_monitor_data(arguments))
