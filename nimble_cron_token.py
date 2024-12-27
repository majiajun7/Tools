import json
import urllib3
import requests
urllib3.disable_warnings()
certificate = [('10.20.112.20', 'jb$CE8w7azgCwC9R'),
               ('10.20.112.40', '^vR9R#Q4^@75RPb#'),
               ('10.20.112.30', 'j85AA6ge55@wjGc')]
result_lst = []
content = ''
for ipaddress, password in certificate:
    host = "https://%s:5392/" % ipaddress
    url = "v1/tokens"
    data = {"data": {"username": 'admin', "password": password}}
    result = requests.post(host + url, json.dumps(data), verify=False).json()
    token = result["data"]["session_token"]
    content += ipaddress + ' ' + token + '\n'

open('/tmp/nimble_token.txt', 'w').write(content)
