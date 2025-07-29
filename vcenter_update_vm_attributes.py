#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
vCenter VM属性更新脚本
从Excel表格读取数据并更新vCenter虚拟机的自定义属性
根据虚拟机名称进行匹配
"""

import ssl
import atexit
import logging
import pandas as pd
from pyVim import connect
from pyVmomi import vim, vmodl
import re
import urllib3

# 禁用SSL警告
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# ========== 配置参数 ==========
VCENTER_HOST = 'https://testvcenter.das-security.cn'  # vCenter服务器地址
VCENTER_USER = 'administrator@vsphere.local'  # vCenter用户名
VCENTER_PASSWORD = 'H#Tq@KS97HQy^kw!'  # vCenter密码
VCENTER_PORT = 443  # vCenter端口

EXCEL_FILE = '综合业务区-虚拟机归属清单.xlsx'  # Excel文件路径

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('vcenter_update.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class VCenterManager:
    """vCenter连接和操作管理类"""
    
    def __init__(self):
        self.si = None
        self.content = None
        self.vm_cache = {}  # 虚拟机名称到VM对象的缓存
        
    def connect(self):
        """连接到vCenter"""
        try:
            # 忽略SSL证书验证
            context = ssl._create_unverified_context()
            
            # 处理主机地址（去除https://前缀）
            host = VCENTER_HOST
            if host.startswith('https://'):
                host = host.replace('https://', '')
            elif host.startswith('http://'):
                host = host.replace('http://', '')
            
            # 连接到vCenter
            self.si = connect.SmartConnect(
                host=host,
                user=VCENTER_USER,
                pwd=VCENTER_PASSWORD,
                port=VCENTER_PORT,
                sslContext=context
            )
            
            # 注册退出时断开连接
            atexit.register(connect.Disconnect, self.si)
            
            self.content = self.si.RetrieveContent()
            logger.info(f"成功连接到vCenter: {VCENTER_HOST}")
            
            # 构建虚拟机缓存
            self._build_vm_cache()
            
            return True
            
        except Exception as e:
            logger.error(f"连接vCenter失败: {str(e)}")
            return False
    
    def _build_vm_cache(self):
        """构建虚拟机缓存，加速查找"""
        try:
            logger.info("正在构建虚拟机缓存...")
            
            # 获取所有虚拟机
            container = self.content.viewManager.CreateContainerView(
                self.content.rootFolder, [vim.VirtualMachine], True
            )
            
            vm_count = 0
            for vm in container.view:
                try:
                    # 跳过模板
                    if hasattr(vm, 'config'):
                        try:
                            if vm.config and hasattr(vm.config, 'template') and vm.config.template:
                                continue
                        except:
                            pass
                    
                    # 将虚拟机添加到缓存
                    self.vm_cache[vm.name] = vm
                    vm_count += 1
                    
                except Exception as e:
                    logger.debug(f"无法缓存虚拟机: {str(e)}")
                    continue
            
            container.Destroy()
            logger.info(f"虚拟机缓存构建完成，共缓存 {vm_count} 个虚拟机")
            
        except Exception as e:
            logger.error(f"构建虚拟机缓存失败: {str(e)}")
    
    def get_vm_by_name(self, vm_name):
        """根据虚拟机名称查找虚拟机（从缓存中）"""
        return self.vm_cache.get(vm_name, None)
    
    def update_vm_custom_attributes(self, vm, attributes):
        """更新虚拟机的自定义属性"""
        try:
            # 获取自定义字段管理器
            cfm = self.content.customFieldsManager
            
            # 获取现有的自定义字段
            existing_fields = {}
            for field in cfm.field:
                existing_fields[field.name] = field.key
            
            # 创建不存在的自定义字段
            for attr_name in attributes.keys():
                if attr_name not in existing_fields:
                    logger.info(f"创建新的自定义字段: {attr_name}")
                    field = cfm.AddFieldDefinition(
                        name=attr_name,
                        moType=vim.VirtualMachine.__name__
                    )
                    existing_fields[attr_name] = field.key
            
            # 更新VM的自定义属性值
            for attr_name, attr_value in attributes.items():
                if attr_value and str(attr_value).strip():  # 确保值不为空
                    field_key = existing_fields[attr_name]
                    # 使用setCustomValue方法设置自定义字段值
                    self.content.customFieldsManager.SetField(
                        entity=vm,
                        key=field_key,
                        value=str(attr_value)
                    )
                    logger.info(f"VM {vm.name}: 设置 {attr_name} = {attr_value}")
            
            return True
            
        except Exception as e:
            logger.error(f"更新VM属性失败 ({vm.name}): {str(e)}")
            return False

def clean_vm_name(vm_name_str):
    """清理虚拟机名称"""
    if pd.isna(vm_name_str):
        return None
    
    # 转换为字符串并去除空格
    vm_name = str(vm_name_str).strip()
    
    # 如果名称为空，返回None
    if not vm_name:
        return None
    
    return vm_name

def main():
    """主函数"""
    logger.info("="*50)
    logger.info("开始执行vCenter VM属性更新任务")
    logger.info("="*50)
    
    # 读取Excel文件
    try:
        df = pd.read_excel(EXCEL_FILE)
        logger.info(f"成功读取Excel文件: {EXCEL_FILE}")
        logger.info(f"Excel文件包含 {len(df)} 条记录")
        
        # 标准化列名
        df.columns = df.columns.str.strip()
        
        # 检查必需的列
        required_columns = ['VM', '资源使用人', '使用人部门', '资产编号']
        missing_columns = [col for col in required_columns if col not in df.columns]
        
        if missing_columns:
            logger.error(f"Excel文件缺少必需的列: {missing_columns}")
            return
            
    except Exception as e:
        logger.error(f"读取Excel文件失败: {str(e)}")
        return
    
    # 连接vCenter
    vcenter = VCenterManager()
    if not vcenter.connect():
        logger.error("无法连接到vCenter，程序退出")
        return
    
    # 处理每条记录
    success_count = 0
    failed_count = 0
    
    for index, row in df.iterrows():
        try:
            # 清理虚拟机名称
            vm_name = clean_vm_name(row['VM'])
            
            if not vm_name:
                logger.warning(f"第 {index + 2} 行: 无效的虚拟机名称 '{row['VM']}'")
                failed_count += 1
                continue
            
            logger.info(f"\n处理第 {index + 2} 行: 虚拟机名称={vm_name}")
            
            # 查找虚拟机
            vm = vcenter.get_vm_by_name(vm_name)
            
            if not vm:
                logger.warning(f"未找到名称为 '{vm_name}' 的虚拟机")
                failed_count += 1
                continue
            
            # 准备要更新的属性
            attributes = {
                'CMDB_ID': row.get('资产编号', ''),
                'VM_Owner': row.get('资源使用人', ''),
                'Department': row.get('使用人部门', '')
            }
            
            # 过滤空值
            attributes = {k: v for k, v in attributes.items() 
                         if pd.notna(v) and str(v).strip()}
            
            if not attributes:
                logger.warning("没有有效的属性需要更新")
                failed_count += 1
                continue
            
            # 更新VM属性
            if vcenter.update_vm_custom_attributes(vm, attributes):
                success_count += 1
                logger.info(f"✓ 成功更新VM: {vm.name}")
            else:
                failed_count += 1
                
        except Exception as e:
            logger.error(f"处理第 {index + 2} 行时出错: {str(e)}")
            failed_count += 1
    
    # 输出统计信息
    logger.info("\n" + "="*50)
    logger.info("更新任务完成！")
    logger.info(f"成功: {success_count} 个虚拟机")
    logger.info(f"失败: {failed_count} 个虚拟机")
    logger.info(f"总计: {success_count + failed_count} 个虚拟机")
    logger.info("="*50)

if __name__ == "__main__":
    main()