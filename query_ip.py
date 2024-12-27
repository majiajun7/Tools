import Excel_operation
file = open("ip.txt", "r")
text = file.read()
text = text.split("\n")
work = Excel_operation.ExcelOperation("zichan9.26.xlsx", "Sheet1")
result = []

for ip_str in text:
    i = 1
    while i <= 260:
        if work.read_excel(i, 1) == ip_str:
            result.append([ip_str, work.read_excel(i, 4)])
        if work.read_excel(i, 8) == ip_str:
            result.append([ip_str, work.read_excel(i, 11)])
        i += 1
for result_str in result:
    print(result_str)

