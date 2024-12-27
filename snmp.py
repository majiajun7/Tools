from pysnmp.hlapi import *

def get_snmp_data(host, community, oid):
    """
    使用SNMP v2c获取OID数据。

    :param host: SNMP设备的IP或主机名。
    :param community: 社区字符串。
    :param oid: 要获取的OID。
    :return: 返回OID的值。
    """
    errorIndication, errorStatus, errorIndex, varBinds = next(
        getCmd(SnmpEngine(),
               CommunityData(community),
               UdpTransportTarget((host, 161)),
               ContextData(),
               ObjectType(ObjectIdentity(oid)))
    )

    if errorIndication:
        print(errorIndication)
    elif errorStatus:
        print('%s at %s' % (errorStatus.prettyPrint(),
                            errorIndex and varBinds[int(errorIndex) - 1][0] or '?'))
    else:
        for varBind in varBinds:
            return varBind[1].prettyPrint()

# 示例：
if __name__ == "__main__":
    HOST = '10.20.254.54'  # 设备的IP
    COMMUNITY = 'DasNet@snmp'  # 社区字符串
    OID = '1.3.6.1.2.1.31.1.1.1.18'  # 例如，这是系统描述的OID

    result = get_snmp_data(HOST, COMMUNITY, OID)
    print(f"Result for OID {OID} is: {result}")