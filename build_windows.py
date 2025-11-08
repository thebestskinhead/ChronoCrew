#!/usr/bin/env python3
"""
Windows打包脚本
"""
import os
import subprocess
import sys

def install_dependencies():
    """安装依赖"""
    print("正在安装依赖...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])

def build_windows():
    """构建Windows可执行文件"""
    print("正在构建Windows可执行文件...")
    
    # 创建PyInstaller spec文件
    spec_content = """# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['wsgi.py'],
    pathex=[],
    binaries=[],
    datas=[],
    hiddenimports=[
        'schedule.model',
        'schedule.application', 
        'schedule.domain',
        'schedule.infrastructure',
        'schedule.interfaces.web',
        'flask_cors',
        'sqlalchemy',
        'openpyxl',
        'xlsxwriter',
        'pydantic'
    ],
    hookspath=[],
    hooksconfig={},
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
    name='schedule_backend',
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
    icon=None,
)
"""
    
    with open('schedule.spec', 'w') as f:
        f.write(spec_content)
    
    # 使用PyInstaller构建
    subprocess.check_call([sys.executable, "-m", "PyInstaller", "schedule.spec"])
    
    # 清理临时文件
    if os.path.exists('schedule.spec'):
        os.remove('schedule.spec')
    
    print("Windows可执行文件构建完成！")
    print("可执行文件位置: dist/schedule_backend.exe")

def main():
    try:
        install_dependencies()
        build_windows()
        print("\n打包完成！双击 dist/schedule_backend.exe 即可运行")
    except Exception as e:
        print(f"打包失败: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()