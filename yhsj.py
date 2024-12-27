def yhsj(row_num):
    for row in range(1, row_num + 1):
        text = str()
        # print('处理第%d行' % row)
        for i in range(1, row + 1):
            if i == 1 or i == row:
                text += '1 '
            else:
                num = syh[i - 2] + syh[i - 1]
                text += str(num) + ' '
        syh = list(map(int, text.split()))
        print(text)

yhsj(15)
