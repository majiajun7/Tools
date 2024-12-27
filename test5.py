import pandas as pd

table1 = [['192.168.3.2','0894-efb8-3a56']]
table2 = [['0894-efb8-3a56','GE0/0/20','AH_DMZ_I01_AS01','I01'],['0894-efb8-3a56','GE0/0/21','AH_DMZ_I01_AS01','I01']]
table1_columns = ["IP", "MAC"]
table2_columns = ["MAC", "Port", "Switch", "Rack"]
table1_df = pd.DataFrame(table1, columns=table1_columns)
table2_df = pd.DataFrame(table2, columns=table2_columns)

existing_table = pd.merge(table1_df, table2_df, on='MAC', how='outer')

table3 = [['192.168.3.3','0894-efb8-3a57'],['192.168.3.4','0894-efb8-3a58'],['192.168.3.2','0894-efb8-3a56']]
# table4 = [['0894-efb8-3a56','GE0/0/20','AH_DMZ_I01_AS01','I01'],['0894-efb8-3a56','GE0/0/21','AH_DMZ_I01_AS01','I01']]
table4 = [['0894-efb8-3a57',None,'AH_DMZ_I01_AS01','I01'],['0894-efb8-3a58',None,'AH_DMZ_I01_AS01','I01'],['0894-efb8-3a56',None,None,None],['0894-efb8-3a56',None,None,None]]
table3_columns = ["IP", "MAC"]
table4_columns = ["MAC", "Port", "Switch", "Rack"]
table3_df = pd.DataFrame(table3, columns=table3_columns)
table4_df = pd.DataFrame(table4, columns=table4_columns)

merged_table = pd.merge(table3_df, table4_df, on='MAC', how='outer')

# 列表定义需要检查的列
columns_to_check = ["Port", "Switch", "Rack"]
for index, row in existing_table.iterrows():
    if row['MAC'] in merged_table['MAC'].values:
        # 找出新表与旧表中MAC相等的所有行
        mac_rows = merged_table[merged_table['MAC'] == row['MAC']]

        # 遍历新表MAC相等的所有行
        for i, r in mac_rows.iterrows():
            matched = False  # 添加一个标志来检查是否匹配到了一个行
            # 遍历指定的列
            for column in columns_to_check:
                # 上一次不为null，当前为null
                if not pd.isna(row[column]) and pd.isna(r[column]):
                    # 使用i来在新表中定位该行
                    merged_table.at[i, column] = row[column]

                    matched = True
            if matched:  # 如果匹配到了一行，就跳出循环
                break

print(merged_table)
