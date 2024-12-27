import os
import time

previous_files = set(os.listdir(r'C:\Users\Administrator\Desktop'))
while True:
    time.sleep(1)
    current_files = set(os.listdir(r'C:\Users\Administrator\Desktop'))

    new_files = current_files - previous_files
    removed_files = previous_files - current_files

    if new_files:
        print('发现新文件:%s' % new_files)

    if removed_files:
        print('文件被删除:%s' % removed_files)

    previous_files = current_files
