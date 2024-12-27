l1 = [4, 5, 6]
l2 = [7, 8, 9]

n1 = int(''.join(str(i) for i in l1[::-1]))
n2 = int(''.join(str(i) for i in l2[::-1]))
print([int(i) for i in str(n1 + n2)[::-1]])




# num = 0
# def sum(lst, x=None):
#     global num
#     if x is None:
#         x = len(lst) - 1
#     if x == 0:
#         print(lst[1])
#         return lst[1]
#     else:
#         # num += sum(lst, x - 1)
#         print(lst[x - 1] + lst[x])
#         return lst[x - 1] + lst[x]
#     # for num in range(1, x + 1):
#
# sum(l1)
