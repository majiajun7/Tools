from Excel_operation import ExcelOperation
import json

work = ExcelOperation("网络普通设备.xlsx", "Sheet1")
result = []
i = 1  # 起始行数
while i <= 183:  # 结束行数每次修改
    ip = work.read_excel(i, 1)
    server_name = work.read_excel(i, 2)
    area = work.read_excel(i, 3)
    result.append(
        {
            "targets": ["%s" % ip],
            "labels": {
                # "instance": ip,
                "server_name": server_name,
                "owner": "1",
                # "area": "hz_device"
                # "area": "hz_office"
            }
        }
    )
    if area == "办公网网络设备":
        result[i - 1]["labels"]["area"] = "hz_office"
    elif area == "设备网网络设备":
        result[i - 1]["labels"]["area"] = "hz_device"
    elif area == "数据中心网络设备":
        result[i - 1]["labels"]["area"] = "hz_datacenter"

    # print(ip, server_name)
    i += 1
print(json.dumps(result, indent=4))
