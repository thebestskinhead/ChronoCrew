#!/usr/bin/env python3
"""
一键打包脚本 - 同时构建Linux和Windows版本
"""
import os
import sys
import platform

def main():
    print("排班系统后端打包工具")
    print("=" * 50)
    
    # 检查当前操作系统
    current_os = platform.system()
    print(f"当前操作系统: {current_os}")
    
    if current_os == "Linux":
        print("\n在Linux系统上，可以构建Linux版本")
        print("运行命令: python3 build_linux.py")
        print("\nWindows版本需要在Windows系统上构建")
        print("或者使用交叉编译工具")
        
    elif current_os == "Windows":
        print("\n在Windows系统上，可以构建Windows版本")
        print("运行命令: python build_windows.py")
        print("\nLinux版本需要在Linux系统上构建")
        
    else:
        print(f"\n不支持的操作系统: {current_os}")
        print("请在Linux或Windows系统上运行此脚本")
    
    print("\n" + "=" * 50)
    print("打包说明:")
    print("1. 确保已安装Python 3.7+")
    print("2. 运行对应的构建脚本")
    print("3. 生成的可执行文件在dist目录下")
    print("4. Linux版本: ./dist/schedule_backend")
    print("5. Windows版本: dist/schedule_backend.exe")

if __name__ == "__main__":
    main()