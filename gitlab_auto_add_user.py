import time

print("%s info:程序开始运行..." % time.strftime("%Y-%m-%d %H:%M:%S", time.localtime()))
import LDAP_operation
import gitlab_class

git = gitlab_class.Gitlab("root", "378TxW@4h45sfeu", "192.168.34.2")

user_info = LDAP_operation.get_userinfo()
# print(user_info)

while True:
    i = 0
    new_user_info = LDAP_operation.get_userinfo()

    for info in new_user_info:
        if info not in user_info:
            user_info.append(new_user_info[i])
            print("%s info:检测到新增用户 %s %s" % (
                time.strftime("%Y-%m-%d %H:%M:%S", time.localtime()), new_user_info[i][0], new_user_info[i][1]))
            git.add_user(new_user_info[i][0], new_user_info[i][1])
        i += 1

    # sleep(1)
