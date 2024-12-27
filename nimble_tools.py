import json
import sys

import urllib3
import requests

urllib3.disable_warnings()


class Nimble:
    def __init__(self, ipaddress):
        self.host = "https://%s:5392/" % ipaddress
        for line in open('/tmp/nimble_token.txt', 'r').read().split('\n'):
            if line.split(' ')[0] == ipaddress:
                self.session = line.split(' ')[1]

    def get_volume_detail(self):
        url = "v1/volumes/detail"
        header = {"X-Auth-Token": self.session}
        response_json = requests.get(self.host + url, headers=header, verify=False).json()
        return_list = []
        for volume in response_json["data"]:
            new_dict = {"id": volume["id"], "name": volume["name"]}
            return_list.append(new_dict)
        return json.dumps(return_list)

    def get_volume_read_iops_avg_5min(self, volume_id):
        url = "v1/volumes/%s" % volume_id
        header = {"X-Auth-Token": self.session}
        response_json = requests.get(self.host + url, headers=header, verify=False).json()
        return response_json["data"]["avg_stats_last_5mins"]["read_iops"]

    def get_volume_write_iops_avg_5min(self, volume_id):
        url = "v1/volumes/%s" % volume_id
        header = {"X-Auth-Token": self.session}
        response_json = requests.get(self.host + url, headers=header, verify=False).json()
        return response_json["data"]["avg_stats_last_5mins"]["write_iops"]

    def get_volume_read_latency_avg_5min(self, volume_id):
        url = "v1/volumes/%s" % volume_id
        header = {"X-Auth-Token": self.session}
        response_json = requests.get(self.host + url, headers=header, verify=False).json()
        return response_json["data"]["avg_stats_last_5mins"]["read_latency"] / 1000

    def get_volume_write_latency_avg_5min(self, volume_id):
        url = "v1/volumes/%s" % volume_id
        header = {"X-Auth-Token": self.session}
        response_json = requests.get(self.host + url, headers=header, verify=False).json()
        return response_json["data"]["avg_stats_last_5mins"]["write_latency"] / 1000

    def get_volume_read_throughput_avg_5min(self, volume_id):
        url = "v1/volumes/%s" % volume_id
        header = {"X-Auth-Token": self.session}
        response_json = requests.get(self.host + url, headers=header, verify=False).json()
        return response_json["data"]["avg_stats_last_5mins"]["read_throughput"]

    def get_volume_write_throughput_avg_5min(self, volume_id):
        url = "v1/volumes/%s" % volume_id
        header = {"X-Auth-Token": self.session}
        response_json = requests.get(self.host + url, headers=header, verify=False).json()
        return response_json["data"]["avg_stats_last_5mins"]["write_throughput"]

    def get_volume_state(self, volume_id):
        url = "v1/volumes/%s" % volume_id
        header = {"X-Auth-Token": self.session}
        response_json = requests.get(self.host + url, headers=header, verify=False).json()
        return response_json["data"]["online"]

    def get_groups_total_size(self):
        url = "v1/groups/detail"
        header = {"X-Auth-Token": self.session}
        response_json = requests.get(self.host + url, headers=header, verify=False).json()
        return response_json["data"][0]["usable_capacity_bytes"]

    def get_groups_use_size(self):
        url = "v1/groups/detail"
        header = {"X-Auth-Token": self.session}
        response_json = requests.get(self.host + url, headers=header, verify=False).json()
        return response_json["data"][0]["usage"]

    def get_disk_detail(self):
        url = "v1/disks/detail"
        header = {"X-Auth-Token": self.session}
        response_json = requests.get(self.host + url, headers=header, verify=False).json()
        return_list = []
        for volume in response_json["data"]:
            new_dict = {"id": volume["id"], "name": volume["serial"]}
            return_list.append(new_dict)
        return json.dumps(return_list)

    def __get_disk_detail(self, disk_id):
        url = "v1/disks/%s" % disk_id
        header = {"X-Auth-Token": self.session}
        response_json = requests.get(self.host + url, headers=header, verify=False).json()
        return response_json


    def get_disk_state(self, disk_id):
        disk_detail = self.__get_disk_detail(disk_id)["data"]
        # for disk in disk_detail:
        #     if disk["id"] == disk_id:
        return disk_detail["state"]

    def get_disk_raid_state(self, disk_id):
        disk_detail = self.__get_disk_detail(disk_id)["data"]
        # for disk in disk_detail:
        #     if disk["id"] == disk_id:
        return disk_detail["raid_state"]

    def get_disk_type(self, disk_id):
        disk_detail = self.__get_disk_detail(disk_id)["data"]
        # for disk in disk_detail:
        #     if disk["id"] == disk_id:
        return disk_detail["type"]


    def __get_interface_detail(self, disk_id):
        url = "v1/network_interfaces/%s" % disk_id
        header = {"X-Auth-Token": self.session}
        response_json = requests.get(self.host + url, headers=header, verify=False).json()
        return response_json

    def get_interface_detail(self):
        url = "v1/network_interfaces/detail"
        header = {"X-Auth-Token": self.session}
        response_json = requests.get(self.host + url, headers=header, verify=False).json()
        return_list = []
        for interface in response_json["data"]:
            interface_name = interface["name"] + "_" + interface["controller_name"]
            new_dict = {"id": interface["id"], "name": interface_name}
            return_list.append(new_dict)
        return json.dumps(return_list)

    def get_interface_status(self, interface_id):
        interface_detail = self.__get_interface_detail(interface_id)["data"]
        return interface_detail["link_status"]

    def __get_fc_interface_detail(self, disk_id):
        url = "v1/fibre_channel_interfaces/%s" % disk_id
        header = {"X-Auth-Token": self.session}
        response_json = requests.get(self.host + url, headers=header, verify=False).json()
        return response_json

    def get_fc_interface_detail(self):
        url = "v1/fibre_channel_interfaces/detail"
        header = {"X-Auth-Token": self.session}
        response_json = requests.get(self.host + url, headers=header, verify=False).json()
        return_list = []
        for interface in response_json["data"]:
            interface_name = interface["fc_port_name"] + "_" + interface["controller_name"]
            new_dict = {"id": interface["id"], "name": interface_name}
            return_list.append(new_dict)
        return json.dumps(return_list)

    def get_fc_interface_status(self, interface_id):
        interface_detail = self.__get_fc_interface_detail(interface_id)["data"]
        return interface_detail["online"]


if __name__ == '__main__':
    ipaddress, select = sys.argv[1], sys.argv[2]
    if len(sys.argv) == 4:
        resource_id = sys.argv[3]

    run = Nimble(ipaddress)
    select_dict = {'1': run.get_volume_detail,
                   '2':run.get_volume_write_iops_avg_5min,
                    '3': run.get_volume_read_iops_avg_5min,
                    '4': run.get_volume_write_latency_avg_5min,
                    '5': run.get_volume_read_latency_avg_5min,
                    '6': run.get_volume_write_throughput_avg_5min,
                    '7': run.get_volume_read_throughput_avg_5min,
                    '8': run.get_volume_state,
                    '9': run.get_groups_total_size,
                    '10': run.get_groups_use_size,
                    '11': run.get_disk_detail,
                    '12': run.get_disk_state,
                    '13': run.get_disk_raid_state,
                    '14': run.get_disk_type,
                    '15': run.get_interface_detail,
                    '16': run.get_interface_status,
                    '17': run.get_fc_interface_detail,
                    '18': run.get_fc_interface_status
                   }

    if 'resource_id' in locals():
        print(select_dict[select](resource_id))
    else:
        print(select_dict[select]())
