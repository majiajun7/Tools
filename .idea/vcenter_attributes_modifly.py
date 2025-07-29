#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
vCenter虚拟机自定义属性修改脚本
用于修改指定虚拟机的自定义属性值
"""

from pyVim.connect import SmartConnect, Disconnect
from pyVmomi import vim, vmodl
import ssl
import atexit
import sys


def connect_to_vcenter(host, user, password, port=443):
    """
    连接到vCenter服务器
    
    Args:
        host: vCenter服务器地址
        user: 用户名
        password: 密码
        port: 端口号，默认443
        
    Returns:
        ServiceInstance对象
    """
    # 禁用SSL证书验证（用于自签名证书）
    context = ssl.SSLContext(ssl.PROTOCOL_TLSv1_2)
    context.verify_mode = ssl.CERT_NONE
    
    try:
        si = SmartConnect(
            host=host,
            user=user,
            pwd=password,
            port=port,
            sslContext=context
        )
        
        # 注册退出时断开连接
        atexit.register(Disconnect, si)
        
        print(f"成功连接到vCenter: {host}")
        return si
    
    except Exception as e:
        print(f"连接vCenter失败: {str(e)}")
        sys.exit(1)


def find_vm_by_name(si, vm_name):
    """
    根据名称查找虚拟机
    
    Args:
        si: ServiceInstance对象
        vm_name: 虚拟机名称
        
    Returns:
        VirtualMachine对象，如果找不到返回None
    """
    content = si.RetrieveContent()
    container = content.rootFolder
    viewType = [vim.VirtualMachine]
    recursive = True
    
    containerView = content.viewManager.CreateContainerView(
        container, viewType, recursive
    )
    
    children = containerView.view
    for child in children:
        if child.name == vm_name:
            return child
    
    return None


def get_custom_fields_manager(si):
    """
    获取自定义字段管理器
    
    Args:
        si: ServiceInstance对象
        
    Returns:
        CustomFieldsManager对象
    """
    content = si.RetrieveContent()
    return content.customFieldsManager


def get_or_create_custom_field(cfm, field_name):
    """
    获取或创建自定义字段
    
    Args:
        cfm: CustomFieldsManager对象
        field_name: 字段名称
        
    Returns:
        字段的key值
    """
    # 检查字段是否已存在
    for field in cfm.field:
        if field.name == field_name:
            return field.key
    
    # 如果不存在，创建新字段
    print(f"创建新的自定义字段: {field_name}")
    field_def = cfm.AddFieldDefinition(
        name=field_name,
        moType=vim.VirtualMachine
    )
    return field_def.key


def set_custom_attribute(vm, cfm, field_name, value):
    """
    设置虚拟机的自定义属性
    
    Args:
        vm: VirtualMachine对象
        cfm: CustomFieldsManager对象
        field_name: 字段名称
        value: 字段值
    """
    try:
        # 获取或创建字段
        field_key = get_or_create_custom_field(cfm, field_name)
        
        # 设置字段值
        cfm.SetField(
            entity=vm,
            key=field_key,
            value=value
        )
        
        print(f"成功设置自定义属性 {field_name} = {value}")
        
    except Exception as e:
        print(f"设置自定义属性失败: {str(e)}")


def main():
    """
    主函数
    """
    # vCenter连接参数
    vcenter_host = "testvcenter.das-security.cn"
    vcenter_user = "administrator@vsphere.local"  # 请替换为实际用户名
    vcenter_password = "H#Tq@KS97HQy^kw!"  # 请替换为实际密码
    
    # 要修改的虚拟机名称
    vm_name = "10.50.94.92"
    
    # 要设置的自定义属性
    custom_attributes = {
        "CMDB_ID": "CMDB12345",  # 请替换为实际的CMDB ID
        "VM_Owner": "张三"  # 请替换为实际的负责人
    }
    
    # 连接到vCenter
    si = connect_to_vcenter(vcenter_host, vcenter_user, vcenter_password)
    
    # 查找虚拟机
    print(f"正在查找虚拟机: {vm_name}")
    vm = find_vm_by_name(si, vm_name)
    
    if not vm:
        print(f"未找到虚拟机: {vm_name}")
        sys.exit(1)
    
    print(f"找到虚拟机: {vm.name}")
    
    # 获取自定义字段管理器
    cfm = get_custom_fields_manager(si)
    
    # 设置自定义属性
    for field_name, value in custom_attributes.items():
        set_custom_attribute(vm, cfm, field_name, value)
    
    # 显示当前的自定义属性值
    print("\n当前虚拟机的自定义属性:")
    for field in cfm.field:
        if field.name in custom_attributes:
            for custom_value in vm.customValue:
                if custom_value.key == field.key:
                    print(f"  {field.name}: {custom_value.value}")
                    break
    
    print("\n操作完成!")


if __name__ == "__main__":
    main()

