#!/usr/bin/python3.9
import sys
import time
import psycopg2
import threading


def is_table_locked(table_name):
    # 连接到PostgreSQL数据库
    try:
        conn = psycopg2.connect(host='10.20.120.239', user='postgres', password='^cA&PVp4rrR3Tvs^HPiQ', dbname='script')
        cursor = conn.cursor()

        # 检查表锁定状态
        cursor.execute(f'SELECT pid, mode FROM pg_locks WHERE relation = \'"{table_name}"\'::regclass;')
        locks = cursor.fetchall()

        # 关闭连接
        cursor.close()
        conn.close()

        # 判断表是否处于无法读写的锁定状态
        for lock in locks:
            pid, mode = lock
            if mode == 'AccessExclusiveLock' or mode == 'ExclusiveLock':
                return True
    except Exception as d:
        print("初始化数据库连接失败:", str(d))
        sys.exit()


class MyThread(threading.Thread):
    def __init__(self, uuid, select):
        super().__init__()
        self.uuid = uuid
        self.select = select
        try:
            # 初始化连接
            self.conn = psycopg2.connect(host='10.20.120.239', user='postgres', password='^cA&PVp4rrR3Tvs^HPiQ', dbname='script')
            self.cur = self.conn.cursor()
        except Exception as d:
            print("初始化数据库连接失败:", str(d))
            sys.exit()

    def run(self):
        # 线程的工作逻辑
        if self.select == '1':
            self.cur.execute('SELECT host_disk_read FROM "vCenter_host_disk_io" WHERE host_uuid=\'%s\'' % uuid)
            print(self.cur.fetchone()[0])
        elif self.select == '2':
            self.cur.execute('SELECT host_disk_write FROM "vCenter_host_disk_io" WHERE host_uuid=\'%s\'' % uuid)
            print(self.cur.fetchone()[0])

        self.cur.close()
        self.conn.close()



uuid, select = sys.argv[1], sys.argv[2]

# 设置超时时间
timeout_seconds = 30  # 超时时间设置为30秒

try:
    thread = MyThread(uuid, select)
    thread.setDaemon(True)

    lock_start_time = time.time()
    while True:
        lock_end_time = time.time()
        lock_duration = lock_end_time - lock_start_time

        if is_table_locked('vCenter_host_disk_io') is None:
            start_time = time.time()
            thread.start()
            break
        elif lock_duration > timeout_seconds:
            print("等待锁表超过 %d 秒，退出程序..." % timeout_seconds)
            sys.exit()

    while True:
        end_time = time.time()
        duration = end_time - start_time
        if not thread.is_alive():
            sys.exit()
        elif duration > timeout_seconds:
            print("查询数据库超过 %d 秒，退出程序..." % timeout_seconds)
            sys.exit()

except Exception as e:
    print("发生错误:", str(e))
