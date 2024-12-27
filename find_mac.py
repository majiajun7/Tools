from netmiko import ConnectHandler 
from netmiko import redispatch
import getpass
from datetime import datetime
import time
import os
import readline


device1 = {                                  
    'device_type':'hp_comware',      
    'ip': "10.0.0.40",
    'username':"admin",
    'password':"DBapp@12511133",
} 

def Find_mac():
    mac_addr = input("mac-address: ")
    print("\n查询中...\n")  
    net_connect = ConnectHandler(**device1)           
    output1 = net_connect.send_command("dis mac-ad | in "+mac_addr+"\n")
    if output1 == "":
        print("没有该mac记录")
    else:
        BAGG_1 = output1.split()[3]
        output2 = net_connect.send_command("dis link-aggregation verbose "+BAGG_1+" | in GE"+"\n")
        lldp1 = output2.split()[0].split("(")[0]
        output3 = net_connect.send_command("dis ll nei interface "+ lldp1 + " verbose | in 10.1.")
        mgt1 = output3.split(":")[1].split()[0]

        device2 = {                                  
            'device_type':'hp_comware',      
            'ip': mgt1,
            'username':"admin",
            'password':"$i$XkU4(R&O2Ay4Q",
        }
        net_connect = ConnectHandler(**device2) 
        output4 = net_connect.send_command("dis mac-ad | in "+mac_addr+"\n")
        if "BAGG" not in output4:
            result = output4.split()[3]
            hostname = net_connect.find_prompt().replace('<','').replace('>','')
            print("%s : %s"%(hostname,result))
        else:
            BAGG_2 = output4.split()[3]
            output5 = net_connect.send_command("dis link-aggregation verbose "+BAGG_2+" | in GE"+"\n")
            lldp2 = output5.split()[0].split("(")[0]
            output6 = net_connect.send_command("dis ll nei interface "+ lldp2 + " verbose | in 10.1.")
            mgt2 = output6.split(":")[1].split()[0]
            device3 = {                                  
                'device_type':'hp_comware',      
                'ip': mgt2,
                'username':"admin",
                'password':"$i$XkU4(R&O2Ay4Q",
            }
            net_connect = ConnectHandler(**device3)
            output7 = net_connect.send_command("dis mac-ad | in "+mac_addr+"\n")
            result = output7.split()[3]
            hostname = net_connect.find_prompt().replace('<','').replace('>','')
            print("设备名称:%s \n接口位置:%s"%(hostname,result))
            net_connect.disconnect()
        net_connect.disconnect()
    net_connect.disconnect()

def Find_ip():
    # start = time.time()
    while True: 
        ip_address = input("输入要查询的IP地址: ")          
        ip_octets = ip_address.split('.') 
        if (len(ip_octets) == 4) and (1 <= int(ip_octets[0]) <= 223) and (int(ip_octets[0]) != 127) and (int(ip_octets[0]) != 169 or int(ip_octets[1]) != 254) and (0 <= int(ip_octets[1]) <= 255 and 0 <= int(ip_octets[2]) <= 255 and 0 <= int(ip_octets[3]) <= 255):
            break
        else:
            print("\n无效的IP地址，请重新输入\n")
            continue
    print("\n查询中...\n")
    net_connect = ConnectHandler(**device1)  
    arp = net_connect.send_command("dis arp "+ip_address+" | in "+ip_address+"\n")
    mac_addr = arp.split()[1]
    output1 = net_connect.send_command("dis mac-ad | in "+mac_addr+"\n")
    if output1 == "":
        print("没有该IP记录")
    else:
        BAGG_1 = output1.split()[3]
        output2 = net_connect.send_command("dis link-aggregation verbose "+BAGG_1+" | in GE"+"\n")
        lldp1 = output2.split()[0].split("(")[0]
        output3 = net_connect.send_command("dis ll nei interface "+ lldp1 + " verbose | in 10.1.")
        mgt1 = output3.split(":")[1].split()[0]

        device2 = {                                  
            'device_type':'hp_comware',      
            'ip': mgt1,
            'username':"admin",
            'password':"$i$XkU4(R&O2Ay4Q",
        }
        net_connect = ConnectHandler(**device2) 
        output4 = net_connect.send_command("dis mac-ad | in "+mac_addr+"\n")
        if "BAGG" not in output4:
            result = output4.split()[3]
            hostname = net_connect.find_prompt().replace('<','').replace('>','')
            print("%s : %s"%(hostname,result))
        else:
            BAGG_2 = output4.split()[3]
            output5 = net_connect.send_command("dis link-aggregation verbose "+BAGG_2+" | in GE"+"\n")
            lldp2 = output5.split()[0].split("(")[0]
            output6 = net_connect.send_command("dis ll nei interface "+ lldp2 + " verbose | in 10.1.")
            mgt2 = output6.split(":")[1].split()[0]
            device3 = {                                  
                'device_type':'hp_comware',      
                'ip': mgt2,
                'username':"admin",
                'password':"$i$XkU4(R&O2Ay4Q",
            }
            net_connect = ConnectHandler(**device3)
            output7 = net_connect.send_command("dis mac-ad | in "+mac_addr+"\n")
            result = output7.split()[3]
            hostname = net_connect.find_prompt().replace('<','').replace('>','')
            print("设备名称:%s \n接口位置:%s"%(hostname,result))
            # end = time.time()
            # print(end-start)
            net_connect.disconnect()
        net_connect.disconnect()
    net_connect.disconnect()

print('''
请选择查询对应的操作:

  1.ip地址查询
  2.mac地址查询
  3.quit
    ''')
while True:
	option = input("请输入你的选项: ")
	if option.isdigit() and 1 <= int(option) <= 3 :
		if option == '1':
			Find_ip()
		elif option == '2':
			Find_mac()
		else:
			break
		break
	else:
		continue
   # os.system("pause")  
   #i = os.system("cls")  
































