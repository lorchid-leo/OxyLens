#!/usr/bin/env python3
"""
OxyLens 打包脚本

支持以下打包方式：
- Windows: .exe (PyInstaller)
- macOS: .app (PyInstaller)
- Linux: AppImage
- 通用: .whl (wheel)
"""

import sys
import os
import shutil
import argparse
from pathlib import Path
import subprocess


# 项目根目录
PROJECT_ROOT = Path(__file__).parent
DIST_DIR = PROJECT_ROOT / 'dist'
BUILD_DIR = PROJECT_ROOT / 'build'


def clean():
    """清理构建目录"""
    print("清理构建目录...")
    
    dirs_to_clean = [
        DIST_DIR,
        BUILD_DIR,
        PROJECT_ROOT / 'src' / '__pycache__',
    ]
    
    for d in dirs_to_clean:
        if d.exists():
            if d.is_dir():
                shutil.rmtree(d)
            else:
                d.unlink()
            print(f"  已删除: {d}")
    
    # 清理 .pyc 文件
    for py_file in PROJECT_ROOT.rglob('*.pyc'):
        py_file.unlink()
    
    for pycache in PROJECT_ROOT.rglob('__pycache__'):
        shutil.rmtree(pycache)
    
    print("清理完成\n")


def build_wheel():
    """构建 wheel 包"""
    print("构建 wheel 包...")
    
    try:
        subprocess.run(
            [sys.executable, '-m', 'pip', 'install', 'build', '--quiet'],
            check=True
        )
        
        subprocess.run(
            [sys.executable, '-m', 'build', '--wheel', '--outdir', str(DIST_DIR)],
            cwd=PROJECT_ROOT,
            check=True
        )
        
        print("Wheel 包构建成功!")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"Wheel 包构建失败: {e}")
        return False


def build_pyinstaller(target='onedir', name='OxyLens'):
    """使用 PyInstaller 打包
    
    Args:
        target: 打包目标 ('onedir' 或 'onefile')
        name: 应用名称
    """
    print(f"使用 PyInstaller 打包 ({target})...")
    
    # 确保 PyInstaller 已安装
    try:
        subprocess.run(
            [sys.executable, '-m', 'pip', 'install', 'pyinstaller', '--quiet'],
            check=True
        )
    except subprocess.CalledProcessError:
        print("PyInstaller 安装失败")
        return False
    
    # PyInstaller 参数
    args = [
        sys.executable, '-m', 'PyInstaller',
        '--name', name,
        '--windowed',  # 无控制台窗口
        '--clean',
        '--noconfirm',
    ]
    
    # 根据目标平台设置图标
    if sys.platform == 'darwin':
        icon_path = PROJECT_ROOT / 'assets' / 'icon.icns'
    elif sys.platform == 'win32':
        icon_path = PROJECT_ROOT / 'assets' / 'icon.ico'
    else:
        icon_path = PROJECT_ROOT / 'assets' / 'icon.png'
    
    if icon_path.exists():
        args.extend(['--icon', str(icon_path)])
    
    # 添加数据文件
    ui_path = PROJECT_ROOT / 'ui'
    if ui_path.exists():
        args.extend(['--add-data', f'{ui_path}{os.pathsep}ui'])
    
    # 隐藏导入
    hidden_imports = [
        'numpy',
        'numpy.core._multiarray_umath',
        'scipy',
        'scipy.special._ufuncs_cxx',
        'matplotlib',
        'matplotlib.backends.backend_qtagg',
        'openpyxl',
        'PySide6',
        'PySide6.QtCore',
        'PySide6.QtGui',
        'PySide6.QtQml',
        'PySide6.QtQuick',
        'PySide6.QtWidgets',
    ]
    
    for imp in hidden_imports:
        args.extend(['--hidden-import', imp])
    
    # 排除模块
    excludes = [
        'tkinter',
        'matplotlib.tests',
        'scipy.tests',
        'numpy.tests',
    ]
    
    for exc in excludes:
        args.extend(['--exclude-module', exc])
    
    # 设置目标类型
    if target == 'onefile':
        args.append('--onefile')
    else:
        args.append('--onedir')
    
    # 添加主程序
    args.append(str(PROJECT_ROOT / 'main.py'))
    
    # 运行 PyInstaller
    try:
        result = subprocess.run(args, cwd=PROJECT_ROOT)
        
        if result.returncode == 0:
            print(f"打包成功! 输出目录: {DIST_DIR / name}")
            return True
        else:
            print(f"打包失败，返回码: {result.returncode}")
            return False
            
    except Exception as e:
        print(f"打包过程出错: {e}")
        return False


def build_appimage():
    """构建 AppImage (Linux)"""
    if sys.platform != 'linux':
        print("AppImage 构建仅支持 Linux")
        return False
    
    print("构建 AppImage...")
    
    # 检查 linuxdeploy
    try:
        subprocess.run(['linuxdeploy', '--version'], check=True, capture_output=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("请先安装 linuxdeploy: https://github.com/linuxdeploy/linuxdeploy")
        return False
    
    # 设置环境变量
    env = os.environ.copy()
    env['APPIMAGE_EXTRACT_AND_RUN'] = '1'
    
    # 创建 AppDir
    appdir = DIST_DIR / 'OxyLens.AppDir'
    if appdir.exists():
        shutil.rmtree(appdir)
    
    # 先构建 AppDir
    appdir.mkdir(parents=True)
    
    # 复制必要文件
    shutil.copy(PROJECT_ROOT / 'main.py', appdir / 'main.py')
    shutil.copytree(PROJECT_ROOT / 'src', appdir / 'src')
    shutil.copytree(PROJECT_ROOT / 'ui', appdir / 'ui')
    shutil.copy(PROJECT_ROOT / 'pyproject.toml', appdir / 'pyproject.toml')
    
    # 创建 AppRun
    apprun = appdir / 'AppRun'
    apprun.write_text('''#!/bin/bash
HERE="$(dirname "$(readlink -f "${0}")")"
export PATH="${HERE}/usr/bin:${PATH}"
export LD_LIBRARY_PATH="${HERE}/usr/lib:${LD_LIBRARY_PATH}"
export QT_PLUGIN_PATH="${HERE}/usr/plugins"
exec "${HERE}/usr/bin/python3" "${HERE}/main.py" "$@"
''')
    os.chmod(apprun, 0o755)
    
    print(f"AppDir 已创建: {appdir}")
    print("请使用 linuxdeploy 继续构建 AppImage")
    
    return True


def build_exe():
    """构建 Windows 可执行文件"""
    if sys.platform != 'win32':
        print("Windows 可执行文件构建仅支持 Windows")
        return False
    
    return build_pyinstaller(target='onefile', name='OxyLens')


def build_app():
    """构建 macOS 应用"""
    if sys.platform != 'darwin':
        print("macOS 应用构建仅支持 macOS")
        return False
    
    return build_pyinstaller(target='onedir', name='OxyLens')


def build_all():
    """构建所有可用格式"""
    print("=" * 60)
    print("OxyLens 构建脚本")
    print("=" * 60)
    
    # 清理
    clean()
    
    # 确保输出目录存在
    DIST_DIR.mkdir(exist_ok=True)
    
    # 构建 wheel
    print("\n[1/2] 构建 wheel 包...")
    build_wheel()
    
    # 根据平台构建
    print("\n[2/2] 构建可执行文件...")
    if sys.platform == 'win32':
        build_exe()
    elif sys.platform == 'darwin':
        build_app()
    else:
        build_pyinstaller(target='onedir', name='OxyLens')
    
    print("\n" + "=" * 60)
    print("构建完成!")
    print(f"输出目录: {DIST_DIR}")
    print("=" * 60)


def main():
    parser = argparse.ArgumentParser(description='OxyLens 打包脚本')
    parser.add_argument(
        '--target',
        choices=['wheel', 'exe', 'app', 'appimage', 'all'],
        default='all',
        help='打包目标 (默认: all)'
    )
    parser.add_argument(
        '--clean',
        action='store_true',
        help='构建前清理'
    )
    
    args = parser.parse_args()
    
    if args.clean:
        clean()
    
    # 根据目标执行构建
    if args.target == 'wheel':
        build_wheel()
    elif args.target == 'exe':
        build_exe()
    elif args.target == 'app':
        build_app()
    elif args.target == 'appimage':
        build_appimage()
    else:
        build_all()


if __name__ == '__main__':
    main()
