import pandas as pd
import requests

# 读取 Excel 文件
df = pd.read_excel('2024第三季度信安绩效考核名单.xlsx')


# 获取工号对应的英文名
def get_en_name(employee_code):
    url = f"https://internal6.dbappsecurity.com.cn:65525/attendance/api/oa/getDingByCode?code={employee_code}"
    response = requests.get(url)
    data = response.json()
    if data['success']:
        return data['data']['enName']
    return None


# 假设工号在第一列
for index, row in df.iterrows():
    employee_code = row[0]
    en_name = get_en_name(employee_code)
    # print(f"工号: {employee_code}, 英文名: {en_name}")
    print(en_name + '@dbappsecurity.com.cn')
