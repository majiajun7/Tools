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

    # Helper: safe GET returning list in 'data' or empty list
    def __get_data(self, path, params=None):
        header = {"X-Auth-Token": self.session}
        try:
            r = requests.get(self.host + path, headers=header, params=params or {}, verify=False, timeout=10)
            j = r.json()
            return j.get("data", []) if isinstance(j, dict) else []
        except Exception:
            return []

    # Helper: normalize truthy/falsey safely
    @staticmethod
    def __is_false(val):
        # Treat explicit False/"false"/0 as False
        if isinstance(val, bool):
            return val is False
        if isinstance(val, (int, float)):
            return val == 0
        if isinstance(val, str):
            return val.strip().lower() in ("false", "0", "no")
        return False

    # New: overall system health based on the same dashboard logic
    # 返回数值：0=ok，1=warn，2=error
    def get_system_health_status(self):
        warn_cnt = 0
        err_cnt = 0

        # Arrays: unreachable -> err, unsupported hw config -> warn
        arrays = self.__get_data("v1/arrays/detail")
        for arr in arrays:
            status = arr.get("status")
            if status == "unreachable":
                err_cnt += 1
            # API may expose underscore or camelCase
            is_supported = arr.get("is_supported_hw_config")
            if is_supported is None:
                is_supported = arr.get("isSupportedHwConfig")
            if self.__is_false(is_supported):
                warn_cnt += 1

        # Controllers: fail/alert states + SCM overall
        controllers = self.__get_data("v1/controllers/detail")
        # Pre-build controller state map for NIC checks later
        controller_state_map = {}
        for c in controllers:
            cid = c.get("id") or c.get("controller_id") or c.get("controllerId")
            controller_state_map[cid] = c.get("state")

            power_status = c.get("power_status") or c.get("powerStatus")
            fan_status = c.get("fan_status") or c.get("fanStatus")
            temp_status = c.get("temperature_status") or c.get("temperatureStatus")
            state = c.get("state")

            # Error cases
            if power_status == "ps_failed" or fan_status == "fan_failed" or temp_status == "temperature_failed" or state == "none":
                err_cnt += 1
                continue
            # Warning cases
            if power_status == "ps_alerted" or fan_status == "fan_alerted" or temp_status == "temperature_alerted":
                warn_cnt += 1

            # SCM overall status: if error -> error
            nvme_enabled = c.get("nvme_cards_enabled") or c.get("nvmeCardsEnabled")
            nvme_cards = c.get("nvme_cards") or c.get("nvmeCards") or []
            has_scm = bool(nvme_enabled) and any(
                (card.get("size") or card.get("sizeBytes") or card.get("size_bytes"))
                for card in nvme_cards if isinstance(card, dict)
            )
            if has_scm:
                scm_status = "ok"
                for card in nvme_cards:
                    st = (card.get("state") or "").lower()
                    if st == "failed":
                        scm_status = "error"
                        break
                    # if any disabled and no error, overall becomes disabled, but only 'error' triggers err_cnt per UI logic
                if scm_status == "error":
                    err_cnt += 1

        # Shelves: controller hw_state, disk set sw_state, PSU/FAN/TEMP, SAS link overall
        shelves = self.__get_data("v1/shelves/detail")
        for sh in shelves:
            ctrlrs = sh.get("ctrlrs") or []
            # All controllers' attrset hw_state must be 'ready'
            all_ready = True
            for ctrl in ctrlrs:
                attrsets = ctrl.get("ctrlr_attrset_list") or ctrl.get("ctrlrAttrsetList") or []
                for a in attrsets:
                    hw_state = a.get("hw_state") or a.get("hwState")
                    if hw_state != "ready":
                        all_ready = False
                        break
                if not all_ready:
                    break
            if not all_ready:
                err_cnt += 1
                continue

            # If all ready, then check disk_sets sw_state
            disk_sets = sh.get("disk_sets") or []
            has_non_online_diskset = any((ds.get("sw_state") or ds.get("swState")) != "online" for ds in disk_sets)
            if has_non_online_diskset:
                warn_cnt += 1
                continue

            # PSU/FAN/TEMP overall status must be OK
            psu_status = sh.get("psu_overall_status") or sh.get("psuOverallStatus")
            fan_status = sh.get("fan_overall_status") or sh.get("fanOverallStatus")
            temp_status = sh.get("temp_overall_status") or sh.get("tempOverallStatus")

            # SAS overall status: mimic UI util getOverallSasStatus()
            def _normalize_ports(ctrl):
                return ctrl.get("port_info") or ctrl.get("port_infos") or ctrl.get("portInfo") or []

            def _get_sas_status_by_port_item(port):
                # Default disabled
                status = "disabled"
                if (port.get("port_status") or port.get("portStatus")) == "connected":
                    errors = (port.get("port_errors") or port.get("portErrors") or "").split(",")
                    flags = []
                    for eitem in errors:
                        eitem = (eitem or "").strip()
                        if eitem == "0":
                            flags.append("NONE")
                        elif eitem == "1":
                            flags.append("DEGRADE")
                        elif eitem == "2":
                            flags.append("MISCABLE")
                        elif eitem == "":
                            pass
                        else:
                            # unknown code -> ignore like UI (logs in UI)
                            pass
                    if "MISCABLE" in flags:
                        status = "error"
                    elif "DEGRADE" in flags:
                        status = "warning"
                    else:
                        status = "ok"
                # UI passes (t=True) to treat disabled as ok
                if status == "disabled":
                    status = "ok"
                return status

            sas_overall = "ok"
            if ctrlrs and len(ctrlrs) >= 2:
                a_ports = _normalize_ports(ctrlrs[0])
                b_ports = _normalize_ports(ctrlrs[1])
                # length and status-set checks
                if not a_ports or not b_ports:
                    sas_overall = "error"
                elif len(a_ports) != len(b_ports):
                    sas_overall = "error"
                else:
                    # Every status in A must be present in B (ignore order)
                    a_statuses = [p.get("port_status") or p.get("portStatus") for p in a_ports]
                    b_statuses = [p.get("port_status") or p.get("portStatus") for p in b_ports]
                    mismatch = False
                    for st in a_statuses:
                        if st not in b_statuses:
                            mismatch = True
                            break
                    if mismatch:
                        sas_overall = "error"
                    else:
                        combined = []
                        for p in a_ports:
                            combined.append(_get_sas_status_by_port_item(p))
                        for p in b_ports:
                            combined.append(_get_sas_status_by_port_item(p))
                        if "error" in combined:
                            sas_overall = "error"
                        elif "warning" in combined:
                            sas_overall = "warning"
                        else:
                            sas_overall = "ok"
            else:
                sas_overall = "error"

            if (psu_status != "OK") or (fan_status != "OK") or (temp_status != "OK") or (sas_overall != "ok"):
                # UI treats non-ok SAS as警告
                warn_cnt += 1

        # Disks: map state to err/warn
        disks = self.__get_data("v1/disks/detail")
        for d in disks:
            st = d.get("state")
            if st in ("t_fail", "failed", "removed", "absent"):
                err_cnt += 1
            elif st in ("foreign", "valid"):
                warn_cnt += 1
            elif st in ("void", "in use"):
                pass
            else:
                # Unknown/other -> be conservative
                err_cnt += 1

        # Network interfaces: only consider NICs that belong to active config subnets
        nics = self.__get_data("v1/network_interfaces/detail")
        netcfgs = self.__get_data("v1/network_configs", params={"role": "active"})
        # Build active subnet label set and per-array per-nic label map
        subnet_labels = set()
        array_nic_label_map = {}  # {array_name: {nic_name: [labels]}}
        try:
            if netcfgs:
                cfg = netcfgs[0]
                for s in cfg.get("subnetList", []) or cfg.get("subnets", []) or []:
                    label = s.get("label")
                    if label:
                        subnet_labels.add(label)
                for a in cfg.get("arrayList", []) or cfg.get("arrays", []) or []:
                    name = a.get("name")
                    nic_map = {}
                    for nic_item in a.get("nicList", []) or []:
                        nname = nic_item.get("name")
                        lab = nic_item.get("subnetLabel") or nic_item.get("subnet_label")
                        if nname:
                            nic_map.setdefault(nname, [])
                            if lab:
                                nic_map[nname].append(lab)
                    if name:
                        array_nic_label_map[name] = nic_map
        except Exception:
            pass

        for nic in nics:
            link_status = nic.get("link_status") or nic.get("linkStatus")
            ctrlr_id = nic.get("controller_id") or nic.get("controllerId")
            # Skip NICs whose controller state is 'none'
            if controller_state_map.get(ctrlr_id) == "none":
                continue
            array_obj = nic.get("arrayObject") or {}
            array_name = (array_obj.get("name") if isinstance(array_obj, dict) else None) or nic.get("array_name") or nic.get("arrayName")
            nic_name = nic.get("name")

            count_match = 0
            if array_name and nic_name and array_name in array_nic_label_map:
                labels = array_nic_label_map[array_name].get(nic_name, [])
                for lab in labels:
                    if lab in subnet_labels:
                        count_match += 1
                        break
            # If NIC is part of active config, then link down -> error
            if count_match > 0 and link_status == "link_status_down":
                err_cnt += 1

        # Fibre Channel interfaces: link fault -> error (only if FC present)
        fc_intfs = self.__get_data("v1/fibre_channel_interfaces/detail")
        if fc_intfs:
            for fc in fc_intfs:
                link_info = fc.get("link_info") or fc.get("linkInfo") or {}
                op = link_info.get("operational_status") or link_info.get("operationalStatus")
                if op == "plat_fc_operational_status_fault":
                    err_cnt += 1

        # Final status: 0=ok, 1=warn, 2=error
        if err_cnt > 0:
            return 2
        if warn_cnt > 0:
            return 1
        return 0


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
                    '18': run.get_fc_interface_status,
                    '19': run.get_system_health_status
                   }

    if 'resource_id' in locals():
        print(select_dict[select](resource_id))
    else:
        print(select_dict[select]())
