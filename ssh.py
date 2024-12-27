import re
import time

import paramiko

# 建立一个sshclient对象
import Excel_operation

# 实例化一个transport对象
transport = paramiko.Transport(('10.0.0.40', 22))
# 建立连接
transport.connect(username='admin', password='DBapp@12511133')
# 将sshclient的对象的transport指定为以上的transport
ssh = paramiko.SSHClient()
ssh._transport = transport
# 执行命令
stdin, stdout, stderr = ssh.exec_command('dis arp')
# 结果放到stdout中，如果有错误将放到stderr中

ip_info = str(stdout.read()).split(r"\r\r\n")

del ip_info[0:10]  # 处理ip头部字段信息
ip_info.pop()  # 处理ip尾部字段信息

ip_list = []
for i in ip_info:
    ip_list.append(i.split())
print(ip_list)  # 输出IP信息全部字段

# 读ip文本取出对应mac
# with open('ip.txt', "r") as content:
#     ip_txt_list = content.read().split()
#     print(ip_txt_list)
#     for i in ip_txt_list:
#         for a in ip_list:
#             if i == a[0]:
#                 print(a[0], a[1])
#     exit()


# 取出已用ip列表
use_ip = []
for i in ip_list:
    ip = re.findall("10.20.12[0-1]\..*?", i[0])
    if ip:
        use_ip.append(i[0])

# print(i[0])
# print("-" * 10)


# 创建全部ip列表
ip_total = []
for i in range(2, 255):  # # 0,1,255除外
    ip_address = "10.20.120.%s" % i
    ip_address_1 = "10.20.121.%s" % i
    ip_total.append(ip_address)
    ip_total.append(ip_address_1)
# print(ip_total)


# 计算未使用ip
not_use_ip = []
for i in ip_total:
    if i not in use_ip:
        not_use_ip.append(i)
# print(not_use_ip)

for i in not_use_ip:
    print(i)

# work = Excel_operation.ExcelOperation("120、121网段资产.xlsx", "120网段")
# a = 1
# while a <= 255:
#     if work.read_excel(a, 1) in use_ip:
#         work.write_excel(a, 8, "是")
#     a += 1

print("120/121 网段已用ip有 %s 个" % len(use_ip))
print("120/121 网段未使用ip有 %s 个" % len(not_use_ip))

# 关闭连接
ssh.close()
