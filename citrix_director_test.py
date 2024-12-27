import requests
from requests_ntlm import HttpNtlmAuth

# 过滤会话处于活动状态
# SERVICE_URL = 'http://10.50.60.2/Citrix/Monitor/OData/v1/data/?$format=json'
# SERVICE_URL = 'http://10.50.60.2/Citrix/Monitor/OData/v1/data/Sessions/?$format=json&$filter=ConnectionState eq 5'
# SERVICE_URL = 'http://10.50.60.2/Citrix/Monitor/OData/v1/data/Users/?$format=json'
# SERVICE_URL = 'http://10.50.60.2/Citrix/Monitor/OData/v1/Data/Hypervisors/?$format=json'
# SERVICE_URL = 'http://10.50.60.2/Citrix/Monitor/OData/v1/Data/Machines/?$format=json'  # 机器
# SERVICE_URL = 'http://10.50.60.2/Citrix/Monitor/OData/v1/Data/DesktopGroups/?$format=json'  # 交付组
# SERVICE_URL = 'http://10.50.60.2/Citrix/Monitor/OData/v1/Data/Connections/?$format=json'  # 连接
# SERVICE_URL = 'http://10.50.60.2/Citrix/Monitor/OData/v1/Data/ConnectionFailureCategories/?$format=json'  # 连接失败类型
# SERVICE_URL = "http://10.50.60.2/Citrix/Monitor/OData/v1/Data/ConnectionFailureLogs/?$format=json&$filter=CreatedDate ge datetime'2023-03-22T00:00:00' and CreatedDate le datetime'2023-03-23T23:59:59'"  # 连接失败日志
# SERVICE_URL = 'http://10.50.60.2/Citrix/Monitor/OData/v1/Data/FailureLogSummaries/?$format=json'  # 连接失败记录
session = requests.Session()
# session.auth = HttpNegotiateAuth(username='corp\\ahcitrixadmin', password='cggH2i6Km!ps1E*Z')
session.auth= HttpNtlmAuth(username='corp\\ahcitrixadmin', password='cggH2i6Km!ps1E*Z')

# theservice = pyodata.Client(SERVICE_URL, session)

# print(session.get(SERVICE_URL).text)  # 调试输出响应文本


import datetime

# 获取当前时间
current_time = datetime.datetime.utcnow()

# 获取过去60分钟的时间点
past_time = current_time - datetime.timedelta(minutes=60)

# 将时间点转换为 OData 格式的字符串
odata_time_format = "%Y-%m-%dT%H:%M:%SZ"
past_time_str = past_time.strftime(odata_time_format)

# 使用筛选条件获取过去60分钟的数据
SERVICE_URL = "http://10.50.60.2/Citrix/Monitor/OData/v1/Data/ConnectionFailureLogs/?$format=json&$filter=CreatedDate ge datetime'%s'" % past_time_str  # 连接失败日志
print(len(session.get(SERVICE_URL).json()['value']))
