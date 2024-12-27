import sys
import pymysql

uuid, select = sys.argv[1], sys.argv[2]
conn = pymysql.connect(host='10.50.67.51', user='root', password='PlnUOPpDMk', port=32001, database='script')
cur = conn.cursor()
if select == '1':
    cur.execute('SELECT host_disk_read FROM vCenter_host_disk_io WHERE host_uuid=\'%s\'' % uuid)
    print(cur.fetchone()[0])
if select == '2':
    cur.execute('SELECT host_disk_write FROM vCenter_host_disk_io WHERE host_uuid=\'%s\'' % uuid)
    print(cur.fetchone()[0])
cur.close()
conn.close()