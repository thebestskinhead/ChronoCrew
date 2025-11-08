#!/usr/bin/env python3
"""
Linux打包脚本
"""
import os
import subprocess
import sys

def install_dependencies():
    """安装依赖"""
    print("正在安装依赖...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])

def build_linux():
    """构建Linux可执行文件"""
    print("正在构建Linux可执行文件...")
    
    # 使用PyInstaller命令行直接构建
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--name=schedule_backend",
        "--onefile",
        "--noconsole",
        "--hidden-import=schedule.model",
        "--hidden-import=schedule.application",
        "--hidden-import=schedule.domain",
        "--hidden-import=schedule.infrastructure",
        "--hidden-import=schedule.interfaces.web",
        "--hidden-import=flask_cors",
        "--hidden-import=sqlalchemy",
        "--hidden-import=openpyxl",
        "--hidden-import=xlsxwriter",
        "--hidden-import=pydantic",
        "wsgi.py"
    ]
    
    subprocess.check_call(cmd)
    
    print("Linux可执行文件构建完成！")
    print("可执行文件位置: dist/schedule_backend")

def main():
    try:
        install_dependencies()
        build_linux()
        print("\n打包完成！运行命令: ./dist/schedule_backend")
    except Exception as e:
        print(f"打包失败: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()