import pymysql


class IP:
    """IP操作类"""

    def __init__(self, database_name):
        # mysql初始化
        try:
            self.db = pymysql.connect(user="root", password="Abc000425.", host="192.168.17.136", database=database_name)
        except pymysql.err.OperationalError:
            print("%s 数据库不存在，正在为您创建。" % database_name)
            db = pymysql.connect(user="root", password="Abc000425.", host="192.168.17.136")
            sql = "CREATE DATABASE IF NOT EXISTS %s CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;" % database_name  # 创建新数据库
            cursor = db.cursor()
            data = cursor.execute(sql)  # 执行sql语句
            print("创建新数据库返回结果是%s" % data)
            self.db = pymysql.connect(user="root", password="Abc000425.", host="192.168.17.136", database=database_name)
        finally:
            self.cursor = self.db.cursor()  # 创建一个游标对象



    def create_label(self, label_name):
        db = pymysql.connect(user="root", password="Abc000425.", host="192.168.17.136", database="ip_info")
        self.cursor = db.cursor()
        sql = "DROP TABLE IF EXISTS ip_list"  # 如果数据表存在，则删除。
        data = self.cursor.execute(sql)  # 执行sql语句
        print("创建数据表执行结果是%s" % data)

    def create_field(self):
        sql = """
        CREATE TABLE ip_list(
            IP_address varchar(255) PRIMARY KEY,
            MAC_address char(14) NOT NULL,
            administrator varchar(255) NOT NULL,
            server_name varchar(255) NOT NULL,
            position varchar(255) NOT NULL,
            create_time TIMESTAMP NOT NULL
        )
        """
        data = self.cursor.execute(sql)  # 执行sql语句
        print("创建字段执行结果是%s" % data)

    def insert(self, data_list):
        sql = "insert into ip_list(IP_address,MAC_address,administrator,server_name,position) values(%s,%s,%s,%s,%s)"
        result = self.cursor.executemany(sql, data_list)
        self.db.commit()
        print("增数据执行结果是%s" % result)

    def update(self, data_list):
        pass

    def select(self, field_value):
        sql = "select ip_list set MAC_address='%s',position='%s' where IP_address=%s" % (
        field_value[1], field_value[4], field_value[0])

    def delete(self, ip_field):
        sql = "delete from ip_list where IP_address='%s'" % ip_field

    def get_ip_list(self, command=None):
        # ssh初始化
        import paramiko
        # 建立一个sshclient对象
        self.ssh = paramiko.SSHClient()
        # 允许将信任的主机自动加入到host_allow 列表，此方法必须放在connect方法的前面
        self.ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        # 调用connect方法连接服务器
        self.ssh.connect(hostname='172.16.0.2', port=22, username='admin', password='uQK$4#bp#uNH')

        stdin, stdout, stderr = self.ssh.exec_command('dis arp')
        # 结果放到stdout中，如果有错误将放到stderr中
        ip_info = str(stdout.read()).split(r"\r\r\n")
        del ip_info[0:10]  # 处理ip头部字段信息
        ip_info.pop()  # 处理ip尾部字段信息
        # for i in ip_info:
        #     print(i)
        # print(len(ip_info))
        ip_list = []
        for i in ip_info:
            ip_list.append((i.split()[0], i.split()[1], "None", "None", i.split()[3]))
        return ip_list

    def check_changes(self):
        import time
        oid_list = self.get_ip_list()  # 初始化ip列表

        new_ip = self.get_ip_list()
        for i in oid_list:
            if i not in new_ip:
                print("%s 检测到ip变更：%s" % (time.strftime("%Y-%m-%d %H:%M:%S", time.localtime()), str(i)))

    def __del__(self):
        self.ssh.close()  # 关闭连接


if __name__ == "__main__":
    ip_operation = IP("ip_info")
    ip_operation.get_ip_list()
    while True:
        ip_operation.check_changes()

