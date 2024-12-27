import os
import subprocess
import re
import psycopg2
import requests
import urllib3
from pymongo import MongoClient

urllib3.disable_warnings()

API_HOST = 'https://10.20.120.8'
API_TOKEN = 'f182947b55ab56a3f4979b7159474ae9'

MONGO_CONNECTION = 'mongodb://reader:SJrws5F6aPjyME@10.20.120.5:27017/cmdb'

DB_PARAMS = {
    'dbname': 'script',
    'user': 'oa_monitor',
    'password': 'DCFqHnA8uv2w^uZZw@DU',
    'host': '10.20.120.239',
    'port': '5432'
}

def get_hosts():
    url = f"{API_HOST}/api/hosts"
    header = {"AccessToken": API_TOKEN, "Content-Type": "application/json"}
    try:
        response = requests.get(url, headers=header, verify=False)
        return response.json()["hosts"]
    except requests.RequestException as e:
        print(f"Error fetching hosts: {e}")
        return []

def get_netstat_connections():
    cmd = 'netstat -ano | findstr "10.20.120.114:1433" | findstr "ESTABLISHED"'
    try:
        return subprocess.check_output(cmd, shell=True).decode()
    except subprocess.SubprocessError as e:
        print(f"Error fetching netstat data: {e}")
        return ""

def process_connections(connections):
    ip_count = {}
    for connection in connections.splitlines():
        match = re.search(r"TCP\s+\d+\.\d+\.\d+\.\d+:\d+\s+(\d+\.\d+\.\d+\.\d+):", connection)
        if match:
            ip = match.group(1)
            ip_count[ip] = ip_count.get(ip, 0) + 1
    return ip_count

def insert_to_db(ip_count, host_dict, collection):
    with psycopg2.connect(**DB_PARAMS) as conn:
        with conn.cursor() as cur:
            for ip, count in ip_count.items():
                doc = collection.find_one({"data.VIRTUAL_SERVER_INTERNAL_IP": ip})
                ip_name_cmdb = doc.get('data', {}).get('VIRTUAL_SERVER_BeiZhu', "") if doc else ""

                cur.execute("""
                    INSERT INTO oa_db_sample_data (sample_time, source_ip, connection_count, destination_ip, source_ip_name_from_usm, source_ip_name_from_cmdb)
                    VALUES (date_trunc('minute', current_timestamp), %s, %s, %s, %s, %s);
                """, (ip, count, '10.20.120.114', host_dict.get(ip, ""), ip_name_cmdb))

if __name__ == "__main__":
    host_dict = {host["hostIp"]: host["hostname"] for host in get_hosts()}

    client = MongoClient(MONGO_CONNECTION)
    db = client['cmdb']
    collection = db['model_data']

    with open('OA_ACL.txt') as f:


        for line in f.readlines():
            ip = line.replace('\n', '')

            doc = collection.find_one({"data.VIRTUAL_SERVER_INTERNAL_IP": ip})
            ip_name_cmdb = doc.get('data', {}).get('VIRTUAL_SERVER_BeiZhu', "") if doc else ""

            if ip in host_dict.keys():
                print(ip, host_dict[ip], ip_name_cmdb.replace('\n', ' '), sep='\t')
            else:
                print(ip, 'cmdb中不存在')

    # connections = get_netstat_connections()
    # ip_count = process_connections(connections)




    # insert_to_db(ip_count, host_dict, collection)

    # client.close()

    # print("Data has been inserted successfully.")
