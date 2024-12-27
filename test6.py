import json

with open('get_ip_mac_port_config.json.problem') as f:
    config = json.load(f)

print("10.0.0.20" in config["core_switches"])