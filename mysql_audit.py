import pymysql
import time

# 连接配置信息
db_config = {
    'user': 'root',
    'password': 'z4wNk7a3YpwR^8jLDd4F',
    'host': '10.20.121.49',
    'database': 'zentao',
}


# 定义执行查询并记录结果的函数
def query_and_record(c):
    cursor = connection.cursor()
    cursor.execute("SHOW FULL PROCESSLIST")
    rows = cursor.fetchall()

    with open("process_list.txt", "a") as f:
        for row in rows:
            if 'Sleep' not in row and 'SHOW FULL PROCESSLIST' not in row:
                # print(row)
                f.write(str(row) + "\n")

    cursor.close()

connection = pymysql.connect(**db_config)

# 脚本主体部分
while True:
    try:
        query_and_record(connection)

    except Exception as e:
        print(f"发生错误：{e}")

    # finally:
    #     # 关闭数据库连接
    #     connection.close()

    # time.sleep(0.01)  # 每5秒执行一次查询