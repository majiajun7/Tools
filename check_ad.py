import ldap

def check_ad_connection(username, password, domain_controller):
    try:
        ldap.set_option(ldap.OPT_X_TLS_REQUIRE_CERT, ldap.OPT_X_TLS_NEVER)
        conn = ldap.initialize(f"ldaps://{domain_controller}")
        conn.protocol_version = 3
        conn.set_option(ldap.OPT_REFERRALS, 0)
        conn.simple_bind_s(f"{username}@corp.das-security.cn", password)
        return True
    except ldap.INVALID_CREDENTIALS:
        return False
    except ldap.SERVER_DOWN:
        return False

# 加域检测，成功返回1，失败返回0
if check_ad_connection('云桌面研发域零信任', 'Nn2azVtNz%@2jH4@!WBX', '10.20.120.99'):
    print(1)
else:
    print(0)
