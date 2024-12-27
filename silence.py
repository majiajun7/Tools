import requests
import json
import datetime
n = 0
instance = ["10.1.1.16", "10.1.1.17", "10.1.1.18", "10.1.1.19", "10.1.1.20", "10.1.1.21", "10.1.1.32", "10.2.0.24"]
SILENCES_HOUR = 8
for i in instance:
    url = "http://10.20.121.137:9093/api/v2/silences"
    header = {
        "Content-Type": "application/json",
    }
    data = {
        "matchers": [
            {
                "name": "instance",
                "value": i,
                "isRegex": False,
                "isEqual": True
            }
        ],
        "startsAt": datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
        "endsAt": (datetime.datetime.utcnow() + datetime.timedelta(hours=10)).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "createdBy": "接口调用",
        "comment": "接口调用傍晚静音%d小时" % SILENCES_HOUR
    }
    data = json.dumps(data)
    while True:
        try:
            response = requests.post(url, data, headers=header)
        except Exception:
            pass
        else:
            if response.status_code == 200:
                n += 1
                break
            else:
                print(response.text)
print("success create %d silence" % n)
