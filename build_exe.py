"""
打包脚本 - 将vCenter更新工具打包成exe文件
使用PyInstaller进行打包
"""

import os
import sys
import shutil
import subprocess

# 确保安装了必要的包
def install_requirements():
    """安装打包所需的依赖"""
    packages = [
        'pyinstaller',
        'pandas',
        'openpyxl',
        'pyvmomi',
        'urllib3'
    ]
    
    print("正在安装依赖包...")
    for package in packages:
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', package])
    print("依赖包安装完成！")

# 主程序文件
MAIN_SCRIPT = 'vcenter_vm_updater_gui.py'
APP_NAME = 'vCenter VM属性更新工具'
VERSION = '1.0.0'

# PyInstaller命令
def build_exe():
    """使用PyInstaller打包"""
    
    # 基本的PyInstaller命令
    cmd = [
        'pyinstaller',
        '--onefile',  # 打包成单个exe文件
        '--windowed',  # Windows下不显示控制台窗口
        '--name', 'vCenterVMUpdater',  # exe文件名
        '--hidden-import', 'pandas',
        '--hidden-import', 'openpyxl',
        '--hidden-import', 'pyvmomi',
        '--hidden-import', 'pyVim',
        '--hidden-import', 'pyVmomi.VmomiSupport',
        '--hidden-import', 'urllib3',
        '--clean',  # 清理临时文件
    ]
    
    # 如果有图标文件，添加图标参数
    if os.path.exists('icon.ico'):
        cmd.extend(['--icon', 'icon.ico'])
    
    # 添加主脚本（必须放在最后）
    cmd.append(MAIN_SCRIPT)
    
    print(f"正在打包 {APP_NAME}...")
    print("命令:", ' '.join(cmd))
    
    try:
        subprocess.check_call(cmd)
        print("\n打包成功！")
        print(f"可执行文件位置: dist/vCenterVMUpdater.exe")
        
        # 创建使用说明
        create_readme()
        
    except subprocess.CalledProcessError as e:
        print(f"\n打包失败: {e}")
        sys.exit(1)

def create_readme():
    """创建使用说明文件"""
    # 确保dist目录存在
    if not os.path.exists('dist'):
        os.makedirs('dist')
    
    readme_content = f"""# {APP_NAME} v{VERSION}

## 功能介绍
本工具用于批量更新vCenter虚拟机的自定义属性，支持从Excel文件导入数据。

## 使用说明

### 1. 准备Excel文件
Excel文件必须包含以下列：
- VM：虚拟机名称（必须与vCenter中的名称完全一致）
- 资源使用人：将更新到VM_Owner属性
- 使用人部门：将更新到Department属性
- 资产编号：将更新到CMDB_ID属性

### 2. 配置vCenter连接
- vCenter地址：输入vCenter服务器地址（支持https://开头的地址）
- 用户名：通常为 administrator@vsphere.local
- 密码：vCenter登录密码
- 端口：默认443

### 3. 执行更新
1. 点击"浏览"按钮选择Excel文件
2. 填写vCenter连接信息
3. 点击"开始更新"按钮
4. 查看日志了解更新进度和结果

## 注意事项
- 虚拟机名称必须与vCenter中的名称完全匹配
- 程序会自动创建不存在的自定义字段
- 更新过程中可以点击"停止"按钮中止操作
- 程序会保存vCenter地址和用户名（不保存密码）

## 系统要求
- Windows 7/8/10/11
- 需要能够访问vCenter服务器的网络环境

## 故障排除
1. 如果无法连接vCenter，请检查：
   - vCenter地址是否正确
   - 用户名和密码是否正确
   - 网络是否能访问vCenter

2. 如果找不到虚拟机，请检查：
   - Excel中的VM名称是否与vCenter中完全一致
   - 虚拟机是否为模板（模板会被跳过）

## 技术支持
如有问题，请保存日志信息并联系技术支持。
"""
    
    with open('dist/使用说明.txt', 'w', encoding='utf-8') as f:
        f.write(readme_content)
    
    print("已创建使用说明文件: dist/使用说明.txt")

def create_spec_file():
    """创建更详细的spec文件（可选）"""
    spec_content = f"""# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['{MAIN_SCRIPT}'],
    pathex=[],
    binaries=[],
    datas=[],
    hiddenimports=[
        'pandas',
        'openpyxl',
        'pyvmomi',
        'pyVim',
        'pyVmomi.VmomiSupport',
        'urllib3',
        'tkinter',
        'tkinter.ttk',
        'tkinter.filedialog',
        'tkinter.messagebox',
        'tkinter.scrolledtext'
    ],
    hookspath=[],
    hooksconfig={{}},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='vCenterVMUpdater',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    version='version_info.txt' if os.path.exists('version_info.txt') else None,
    icon='icon.ico' if os.path.exists('icon.ico') else None
)
"""
    
    with open('vcenter_updater.spec', 'w', encoding='utf-8') as f:
        f.write(spec_content)
    
    print("已创建spec文件: vcenter_updater.spec")

if __name__ == '__main__':
    print(f"开始打包 {APP_NAME} v{VERSION}")
    print("="*50)
    
    # 检查主脚本是否存在
    if not os.path.exists(MAIN_SCRIPT):
        print(f"错误: 找不到主脚本文件 {MAIN_SCRIPT}")
        sys.exit(1)
    
    # 安装依赖
    install_requirements()
    
    # 创建spec文件（可选）
    # create_spec_file()
    
    # 执行打包
    build_exe()
    
    print("\n打包完成！")
    print("可执行文件和使用说明已生成在 dist 目录中。")