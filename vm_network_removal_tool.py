import sys
import time
import ssl
import pandas as pd

from pyVim.connect import SmartConnect, Disconnect
from pyVmomi import vim, vmodl


def get_vm_by_name(si, vm_name):
    """通过虚拟机名称获取虚拟机对象"""
    content = si.RetrieveContent()
    obj_view = content.viewManager.CreateContainerView(content.rootFolder, [vim.VirtualMachine], True)
    vm_list = obj_view.view
    obj_view.Destroy()
    for vm in vm_list:
        if vm.name == vm_name:
            return vm
    return None


def wait_for_task(task):
    """等待vSphere任务完成并返回最终状态"""
    while task.info.state not in [vim.TaskInfo.State.success, vim.TaskInfo.State.error]:
        time.sleep(1)
    if task.info.state == vim.TaskInfo.State.success:
        return 'success'
    else:
        if hasattr(task.info, 'error') and task.info.error:
            print("Error occurred: ", task.info.error.msg)
            if hasattr(task.info.error, 'errorCode'):
                print("Error code: ", task.info.error.errorCode)
        return 'error'


def power_off_vm(vm):
    """关闭指定的虚拟机"""
    if vm.runtime.powerState == vim.VirtualMachinePowerState.poweredOn:
        task = vm.PowerOffVM_Task()
        return wait_for_task(task)
    return 'already_off'


def power_on_vm(vm):
    """启动指定的虚拟机"""
    if vm.runtime.powerState == vim.VirtualMachinePowerState.poweredOff:
        task = vm.PowerOnVM_Task()
        return wait_for_task(task)
    return 'already_on'


def remove_network_card(si, vm, network_name):
    """从指定虚拟机删除网络接口"""
    for device in vm.config.hardware.device:
        if isinstance(device, vim.vm.device.VirtualEthernetCard) and device.backing.network.name == network_name:
            spec = vim.vm.ConfigSpec()
            nic_changes = []
            nic_spec = vim.vm.device.VirtualDeviceSpec()
            nic_spec.operation = vim.vm.device.VirtualDeviceSpec.Operation.remove
            nic_spec.device = device
            nic_changes.append(nic_spec)
            spec.deviceChange = nic_changes
            task = vm.ReconfigVM_Task(spec=spec)
            return wait_for_task(task)
    raise ValueError("指定的网络接口未找到")


if __name__ == '__main__':
    s = ssl.SSLContext(ssl.PROTOCOL_TLSv1_2)
    s.verify_mode = ssl.CERT_NONE
    si = SmartConnect(host="vd-vc.das-security.cn", user="administrator@vsphere.local", pwd="jh29+$9B$B5F~gmW",
                      sslContext=s, disableSslCertValidation=True)

    try:
        df = pd.read_excel('426表-云桌面.xlsx')
        for vm_name in df['VM']:
            vm = get_vm_by_name(si, vm_name)
            if vm:
                power_off_result = power_off_vm(vm)
                print(f'Power off {vm_name}: {power_off_result}')
                if power_off_result in ['success', 'already_off']:
                    remove_network_result = remove_network_card(si, vm, 'VLAN192')
                    print(f'Removed network card from {vm_name}: {remove_network_result}')
                    if remove_network_result == 'success':
                        power_on_result = power_on_vm(vm)
                        print(f'Power on {vm_name}: {power_on_result}')
            else:
                print(f'VM not found: {vm_name}')
    finally:
        Disconnect(si)
