from pyVim.connect import SmartConnect, Disconnect
from pyVmomi import vim
import ssl
import pandas as pd
import re
from concurrent.futures import ThreadPoolExecutor, as_completed

# vCenter服务器信息，需要根据实际情况进行替换
vcenters = [
    {"host": "10.20.120.56", "user": "administrator@vsphere.local", "password": "3dQgkmjv^85hM7EN", "date": "2023-07-18",
     "description": "IT中心管理VCenter"},
    {"host": "10.21.1.2", "user": "administrator@vsphere.local", "password": "6$m6Fe9BTa5v$dwb", "date": "2023-07-18",
     "description": "IT中心DMZ区VCenter"},
    {"host": "10.50.61.2", "user": "administrator@vsphere.local", "password": "jh29+$9B$B5F~gmW", "date": "2023-07-18",
     "description": "IT中心云桌面VCenter"},
    {"host": "10.70.1.2", "user": "administrator@vsphere.local", "password": "p2NZvbw&WJ%YSP!x", "date": "2023-07-18",
    "description": "IT中心研发域VCenter"},
    {"host": "10.50.64.2", "user": "administrator@vsphere.local", "password": "S&@DvaD32j2j$#5S", "date": "2023-07-18",
     "description": "IT中心产线区VCenter"},
    {"host": "10.50.68.2", "user": "administrator@vsphere.local", "password": "H#Tq@KS97HQy^kw!", "date": "2023-07-18",
     "description": "IT中心测试区VCenter"}
]

# 创建一个不验证SSL证书的上下文
ssl_context = ssl._create_unverified_context()

# 连接到vCenter服务器并返回ServiceInstance
def connect_to_vcenter(vcenter_info):
    return SmartConnect(host=vcenter_info['host'], user=vcenter_info['user'], pwd=vcenter_info['password'], sslContext=ssl_context)

# 获取所有虚拟机对象
def get_all_vms(service_instance):
    content = service_instance.RetrieveContent()
    obj_view = content.viewManager.CreateContainerView(content.rootFolder, [vim.VirtualMachine], True)
    vm_list = obj_view.view
    obj_view.Destroy()
    return vm_list

# 更新虚拟机备注信息
def update_vm_annotation(vm, annotation):
    spec = vim.vm.ConfigSpec()
    spec.annotation = annotation
    task = vm.ReconfigVM_Task(spec)
    task_info = task.info
    while task_info.state not in [vim.TaskInfo.State.success, vim.TaskInfo.State.error]:
        task_info = task.info
    if task_info.state == vim.TaskInfo.State.error:
        raise Exception(task_info.error)
    return task_info.state == vim.TaskInfo.State.success

# 根据虚拟机名称中的IP地址模糊匹配并更新备注
def process_vcenter(vcenter_info, vm_ip_annotation_dict):
    service_instance = connect_to_vcenter(vcenter_info)
    vms = get_all_vms(service_instance)
    for vm in vms:
        vm_name = vm.summary.config.name
        for ip, annotation in vm_ip_annotation_dict.items():
            # 构造正则表达式，匹配以IP结尾的虚拟机名称（可能跟随一些空白字符）
            pattern = re.compile(rf"{ip}\s*$")
            if pattern.search(vm_name):
                success = update_vm_annotation(vm, annotation)
                if success:
                    print(f"Updated VM {vm.name} in {vcenter_info['description']} with annotation: '{annotation}'")
                else:
                    print(f"Failed to update VM {vm.name} in {vcenter_info['host']}")
                    exit()
                break  # 找到匹配后更新备注并停止此虚拟机的检查
    Disconnect(service_instance)

def main():
    df = pd.read_excel('智能检查与终端产品线虚拟机清单0218.xlsx')  # Excel文件路径
    vm_ip_annotation_dict = {row['IP']: row['备注'] for index, row in df.iterrows()}
    print("从Excel表格读取到%d条虚拟机记录" % len(vm_ip_annotation_dict))

    with ThreadPoolExecutor(max_workers=len(vcenters)) as executor:
        futures = [executor.submit(process_vcenter, vcenter, vm_ip_annotation_dict) for vcenter in vcenters]
        for future in as_completed(futures):
            try:
                future.result()
            except Exception as e:
                print(f"Error processing vCenter: {e}")

if __name__ == "__main__":
    main()
