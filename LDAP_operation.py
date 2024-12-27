import ldap
from ldap.controls import SimplePagedResultsControl
import re
# 192.168.34.253
# ldap_connect = ldap.initialize("ldap://192.168.34.253")
ldap_connect = ldap.initialize("ldap://192.168.34.170")
ldap_connect.simple_bind_s("CN=Administrator,CN=Users,DC=nwcorp,DC=das-security,DC=cn", "CXNsHAc$Wn2uX%kw")
base_dn = "OU=杭州安恒信息技术股份有限公司,OU=ORG,DC=nwcorp,DC=das-security,DC=cn"
filter_str = '(&(objectClass=person)(whenCreated=*))'
attr_list = ["whenCreated", "name", "sAMAccountName"]
PAGE_SIZE = 50000
page_ctrl = SimplePagedResultsControl(True, size=PAGE_SIZE, cookie="")


def get_value(elem):
    return elem[2]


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
        user_info.append([str(attr[1]["name"][0], "utf8"), re.findall("b'(.*?)'", str(attr[1]["sAMAccountName"][0]))[0], re.findall("b'(.*?).0Z'", str(attr[1]["whenCreated"][0]))[0]])

    user_info.sort(key=get_value)
    # print(user_info)
    # print(len(user_info))
    return user_info








