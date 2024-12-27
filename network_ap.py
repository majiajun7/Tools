import json
with open('json.txt', 'r') as f:
    data_dict = json.loads(f.read())
for ap in data_dict['data']['apList']:
    # print(ap)
    print(ap['apName'], ap['ipv4Addr'])
