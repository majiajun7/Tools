#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
vCenter VM属性更新工具 - GUI版本
从Excel表格读取数据并更新vCenter虚拟机的自定义属性
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import threading
import queue
import ssl
import atexit
import logging
import pandas as pd
from pyVim import connect
from pyVmomi import vim, vmodl
import re
import urllib3
import os
import json
from datetime import datetime

# 禁用SSL警告
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# 配置文件路径
CONFIG_FILE = 'vcenter_config.json'

class VCenterManager:
    """vCenter连接和操作管理类"""
    
    def __init__(self, host, user, password, port=443):
        self.host = host
        self.user = user
        self.password = password
        self.port = port
        self.si = None
        self.content = None
        self.vm_cache = {}
        
    def connect(self):
        """连接到vCenter"""
        try:
            # 忽略SSL证书验证
            context = ssl._create_unverified_context()
            
            # 处理主机地址（去除https://前缀）
            host = self.host
            if host.startswith('https://'):
                host = host.replace('https://', '')
            elif host.startswith('http://'):
                host = host.replace('http://', '')
            
            # 连接到vCenter
            self.si = connect.SmartConnect(
                host=host,
                user=self.user,
                pwd=self.password,
                port=self.port,
                sslContext=context
            )
            
            # 注册退出时断开连接
            atexit.register(connect.Disconnect, self.si)
            
            self.content = self.si.RetrieveContent()
            
            # 构建虚拟机缓存
            self._build_vm_cache()
            
            return True, f"成功连接到vCenter: {self.host}"
            
        except Exception as e:
            return False, f"连接vCenter失败: {str(e)}"
    
    def _build_vm_cache(self):
        """构建虚拟机缓存，加速查找"""
        try:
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
                    
                except Exception:
                    continue
            
            container.Destroy()
            
        except Exception as e:
            raise Exception(f"构建虚拟机缓存失败: {str(e)}")
    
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
                    field = cfm.AddFieldDefinition(
                        name=attr_name,
                        moType=vim.VirtualMachine.__name__
                    )
                    existing_fields[attr_name] = field.key
            
            # 更新VM的自定义属性值
            for attr_name, attr_value in attributes.items():
                if attr_value and str(attr_value).strip():
                    field_key = existing_fields[attr_name]
                    self.content.customFieldsManager.SetField(
                        entity=vm,
                        key=field_key,
                        value=str(attr_value)
                    )
            
            return True
            
        except Exception as e:
            return False


class VCenterUpdaterGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("vCenter VM属性更新工具")
        self.root.geometry("800x700")
        
        # 设置样式
        style = ttk.Style()
        style.theme_use('clam')
        
        # 任务队列
        self.task_queue = queue.Queue()
        
        # 加载配置
        self.load_config()
        
        # 创建UI
        self.create_widgets()
        
        # 启动队列检查
        self.root.after(100, self.check_queue)
        
    def load_config(self):
        """加载保存的配置"""
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, 'r') as f:
                    self.config = json.load(f)
            except:
                self.config = {}
        else:
            self.config = {}
    
    def save_config(self):
        """保存配置"""
        try:
            with open(CONFIG_FILE, 'w') as f:
                json.dump(self.config, f)
        except:
            pass
    
    def create_widgets(self):
        """创建UI组件"""
        # 主框架
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # vCenter连接信息框架
        vcenter_frame = ttk.LabelFrame(main_frame, text="vCenter连接信息", padding="10")
        vcenter_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        
        # vCenter地址
        ttk.Label(vcenter_frame, text="vCenter地址:").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.host_var = tk.StringVar(value=self.config.get('host', ''))
        host_entry = ttk.Entry(vcenter_frame, textvariable=self.host_var, width=40)
        host_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), pady=2)
        
        # 用户名
        ttk.Label(vcenter_frame, text="用户名:").grid(row=1, column=0, sticky=tk.W, pady=2)
        self.user_var = tk.StringVar(value=self.config.get('user', 'administrator@vsphere.local'))
        user_entry = ttk.Entry(vcenter_frame, textvariable=self.user_var, width=40)
        user_entry.grid(row=1, column=1, sticky=(tk.W, tk.E), pady=2)
        
        # 密码
        ttk.Label(vcenter_frame, text="密码:").grid(row=2, column=0, sticky=tk.W, pady=2)
        self.password_var = tk.StringVar()
        password_entry = ttk.Entry(vcenter_frame, textvariable=self.password_var, show="*", width=40)
        password_entry.grid(row=2, column=1, sticky=(tk.W, tk.E), pady=2)
        
        # 端口
        ttk.Label(vcenter_frame, text="端口:").grid(row=3, column=0, sticky=tk.W, pady=2)
        self.port_var = tk.StringVar(value=self.config.get('port', '443'))
        port_entry = ttk.Entry(vcenter_frame, textvariable=self.port_var, width=10)
        port_entry.grid(row=3, column=1, sticky=tk.W, pady=2)
        
        # Excel文件选择框架
        file_frame = ttk.LabelFrame(main_frame, text="Excel文件", padding="10")
        file_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        
        self.file_var = tk.StringVar()
        file_entry = ttk.Entry(file_frame, textvariable=self.file_var, width=50)
        file_entry.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 5))
        
        browse_btn = ttk.Button(file_frame, text="浏览", command=self.browse_file)
        browse_btn.grid(row=0, column=1)
        
        # 控制按钮框架
        control_frame = ttk.Frame(main_frame)
        control_frame.grid(row=2, column=0, columnspan=2, pady=10)
        
        self.start_btn = ttk.Button(control_frame, text="开始更新", command=self.start_update, state='normal')
        self.start_btn.grid(row=0, column=0, padx=5)
        
        self.stop_btn = ttk.Button(control_frame, text="停止", command=self.stop_update, state='disabled')
        self.stop_btn.grid(row=0, column=1, padx=5)
        
        # 进度框架
        progress_frame = ttk.LabelFrame(main_frame, text="进度", padding="10")
        progress_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        
        self.progress_var = tk.StringVar(value="准备就绪")
        progress_label = ttk.Label(progress_frame, textvariable=self.progress_var)
        progress_label.grid(row=0, column=0, sticky=tk.W)
        
        self.progress_bar = ttk.Progressbar(progress_frame, mode='determinate', length=400)
        self.progress_bar.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=5)
        
        # 统计信息
        self.stats_var = tk.StringVar(value="成功: 0 | 失败: 0 | 总计: 0")
        stats_label = ttk.Label(progress_frame, textvariable=self.stats_var)
        stats_label.grid(row=2, column=0, sticky=tk.W)
        
        # 日志框架
        log_frame = ttk.LabelFrame(main_frame, text="日志", padding="10")
        log_frame.grid(row=4, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=15, width=70)
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 配置grid权重
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(4, weight=1)
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)
        
        # 绑定关闭事件
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        self.is_running = False
        
    def browse_file(self):
        """选择Excel文件"""
        filename = filedialog.askopenfilename(
            title="选择Excel文件",
            filetypes=[("Excel文件", "*.xlsx *.xls"), ("所有文件", "*.*")]
        )
        if filename:
            self.file_var.set(filename)
    
    def log(self, message, level='INFO'):
        """添加日志消息"""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        log_message = f"[{timestamp}] {level}: {message}\n"
        self.task_queue.put(('log', log_message))
    
    def update_progress(self, current, total, message=""):
        """更新进度"""
        self.task_queue.put(('progress', (current, total, message)))
    
    def update_stats(self, success, failed, total):
        """更新统计信息"""
        self.task_queue.put(('stats', (success, failed, total)))
    
    def check_queue(self):
        """检查任务队列"""
        try:
            while True:
                task_type, data = self.task_queue.get_nowait()
                
                if task_type == 'log':
                    self.log_text.insert(tk.END, data)
                    self.log_text.see(tk.END)
                    
                elif task_type == 'progress':
                    current, total, message = data
                    if total > 0:
                        progress = (current / total) * 100
                        self.progress_bar['value'] = progress
                    if message:
                        self.progress_var.set(message)
                        
                elif task_type == 'stats':
                    success, failed, total = data
                    self.stats_var.set(f"成功: {success} | 失败: {failed} | 总计: {total}")
                    
                elif task_type == 'enable_buttons':
                    self.start_btn['state'] = 'normal'
                    self.stop_btn['state'] = 'disabled'
                    
        except queue.Empty:
            pass
        finally:
            self.root.after(100, self.check_queue)
    
    def start_update(self):
        """开始更新"""
        # 验证输入
        if not self.host_var.get():
            messagebox.showerror("错误", "请输入vCenter地址")
            return
        
        if not self.user_var.get():
            messagebox.showerror("错误", "请输入用户名")
            return
        
        if not self.password_var.get():
            messagebox.showerror("错误", "请输入密码")
            return
        
        if not self.file_var.get():
            messagebox.showerror("错误", "请选择Excel文件")
            return
        
        if not os.path.exists(self.file_var.get()):
            messagebox.showerror("错误", "Excel文件不存在")
            return
        
        # 保存配置
        self.config['host'] = self.host_var.get()
        self.config['user'] = self.user_var.get()
        self.config['port'] = self.port_var.get()
        self.save_config()
        
        # 禁用开始按钮，启用停止按钮
        self.start_btn['state'] = 'disabled'
        self.stop_btn['state'] = 'normal'
        
        # 清空日志
        self.log_text.delete(1.0, tk.END)
        
        # 设置运行标志
        self.is_running = True
        
        # 在新线程中执行更新
        update_thread = threading.Thread(target=self.update_worker)
        update_thread.daemon = True
        update_thread.start()
    
    def stop_update(self):
        """停止更新"""
        self.is_running = False
        self.log("正在停止更新任务...", "WARNING")
    
    def update_worker(self):
        """更新工作线程"""
        try:
            self.log("开始执行vCenter VM属性更新任务")
            
            # 读取Excel文件
            self.log(f"读取Excel文件: {self.file_var.get()}")
            df = pd.read_excel(self.file_var.get())
            df.columns = df.columns.str.strip()
            
            # 检查必需的列
            required_columns = ['VM', '资源使用人', '使用人部门', '资产编号']
            missing_columns = [col for col in required_columns if col not in df.columns]
            
            if missing_columns:
                self.log(f"Excel文件缺少必需的列: {missing_columns}", "ERROR")
                return
            
            total_records = len(df)
            self.log(f"Excel文件包含 {total_records} 条记录")
            
            # 连接vCenter
            self.log("正在连接vCenter...")
            vcenter = VCenterManager(
                self.host_var.get(),
                self.user_var.get(),
                self.password_var.get(),
                int(self.port_var.get())
            )
            
            success, message = vcenter.connect()
            if not success:
                self.log(message, "ERROR")
                return
            
            self.log(message)
            self.log(f"已缓存 {len(vcenter.vm_cache)} 个虚拟机")
            
            # 处理每条记录
            success_count = 0
            failed_count = 0
            
            for index, row in df.iterrows():
                if not self.is_running:
                    self.log("更新任务已被用户中止", "WARNING")
                    break
                
                current = index + 1
                self.update_progress(current, total_records, f"处理第 {current}/{total_records} 条记录")
                
                try:
                    # 清理虚拟机名称
                    vm_name = str(row['VM']).strip() if pd.notna(row['VM']) else None
                    
                    if not vm_name:
                        self.log(f"第 {current} 行: 无效的虚拟机名称", "WARNING")
                        failed_count += 1
                        continue
                    
                    # 查找虚拟机
                    vm = vcenter.get_vm_by_name(vm_name)
                    
                    if not vm:
                        self.log(f"第 {current} 行: 未找到虚拟机 '{vm_name}'", "WARNING")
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
                        self.log(f"第 {current} 行: 没有有效的属性需要更新", "WARNING")
                        failed_count += 1
                        continue
                    
                    # 更新VM属性
                    if vcenter.update_vm_custom_attributes(vm, attributes):
                        success_count += 1
                        self.log(f"成功更新VM: {vm_name}")
                    else:
                        failed_count += 1
                        self.log(f"更新VM失败: {vm_name}", "ERROR")
                        
                except Exception as e:
                    self.log(f"处理第 {current} 行时出错: {str(e)}", "ERROR")
                    failed_count += 1
                
                # 更新统计信息
                self.update_stats(success_count, failed_count, current)
            
            # 完成
            self.log("="*50)
            self.log("更新任务完成！")
            self.log(f"成功: {success_count} 个虚拟机")
            self.log(f"失败: {failed_count} 个虚拟机")
            self.log(f"总计: {success_count + failed_count} 个虚拟机")
            
        except Exception as e:
            self.log(f"发生错误: {str(e)}", "ERROR")
            
        finally:
            # 重新启用按钮
            self.task_queue.put(('enable_buttons', None))
            self.is_running = False
    
    def on_closing(self):
        """关闭窗口时的处理"""
        if self.is_running:
            if messagebox.askokcancel("确认", "更新任务正在运行，确定要退出吗？"):
                self.is_running = False
                self.root.destroy()
        else:
            self.root.destroy()


def main():
    root = tk.Tk()
    app = VCenterUpdaterGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()