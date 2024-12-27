import re

import ldap
from ldap.controls import SimplePagedResultsControl
ldap_connect = ldap.initialize("ldap://10.20.120.99")
# ldap_connect.simple_bind_s("CN=8i6PyaRgBH,OU=业务系统,OU=ORG,DC=corp,DC=das-security,DC=cn", "8LAJB#*jCs%kFc@HSxC6")
ldap_connect.simple_bind_s("CN=XgYPcAmb4x,OU=业务系统,OU=ORG,DC=corp,DC=das-security,DC=cn", "ugsFQhZiS4F2MxFygHoN")
# base_dn = "OU=山东安服,OU=安服北区,OU=安全服务部,OU=服务中心,OU=杭州安恒信息技术股份有限公司,OU=ORG,DC=corp,DC=das-security,DC=cn"
base_dn = "OU=杭州安恒信息技术股份有限公司,OU=ORG,DC=corp,DC=das-security,DC=cn"
# filter_str = '(&(objectClass=person)(whenCreated=*))'
filter_str = '(&(objectClass=user)(department=*))'  # (!(userAccountControl:1.2.840.113556.1.4.803:=514))
attr_list = ["whenCreated", "name", "sAMAccountName", "department"]
PAGE_SIZE = 50000
page_ctrl = SimplePagedResultsControl(True, size=PAGE_SIZE, cookie="")


def get_value(elem):
    return elem[1]


def get_userinfo():
    """
    获取LDAP用户信息列表
    :return: 字段格式：[中文名, 英文名, 创建时间（数字）]
    """
    # while True:
    user_id = ldap_connect.search_ext(base_dn, ldap.SCOPE_SUBTREE, filter_str, attr_list, serverctrls=[page_ctrl])
    result_data = ldap_connect.result(user_id)
    # print(result_data[1])
    user_info = []
    for attr in result_data[1]:
        # print(attr[1])
        user_info.append([str(attr[1]["name"][0], "utf8"), re.findall("b'(.*?)'", str(attr[1]["sAMAccountName"][0]))[0], str(attr[1]["department"][0], "utf8")]) # re.findall("b'(.*?).0Z'", str(attr[1]["whenCreated"][0]))[0]]

    user_info.sort(key=get_value)
    print(user_info)
    print(len(user_info))
    return user_info


get_userinfo()
