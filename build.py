#!/usr/bin/env python3
"""
Build script for Breast Cancer Genetic Risk Analyzer
Fixed dependency checking
"""

import sys
import os
import subprocess
import shutil
import importlib.util
from pathlib import Path

def is_package_installed(package_name):
    """Check if a package is installed"""
    try:
        spec = importlib.util.find_spec(package_name)
        return spec is not None
    except Exception:
        return False

def check_dependencies():
    """Check if required packages are installed"""
    required = [
        ('PySide6', 'PySide6'),
        ('matplotlib', 'matplotlib'), 
        ('reportlab', 'reportlab'),
        ('numpy', 'numpy'),
        ('pyinstaller', 'PyInstaller')  # Note: module name is PyInstaller
    ]
    
    print("\n🔍 Checking dependencies...")
    all_ok = True
    
    for display_name, import_name in required:
        if is_package_installed(import_name):
            print(f"  ✓ {display_name}")
        else:
            print(f"  ✗ {display_name} (missing)")
            all_ok = False
    
    if not all_ok:
        print("\n❌ Missing dependencies. Please install with:")
        print("pip install PySide6 matplotlib reportlab numpy pyinstaller")
        return False
    
    return True

def clean_build_dirs():
    """Clean previous build directories"""
    dirs_to_clean = ['build', 'dist', '__pycache__']
    for dir_name in dirs_to_clean:
        if os.path.exists(dir_name) and os.path.isdir(dir_name):
            shutil.rmtree(dir_name)
    
    # Clean spec files
    for spec_file in Path('.').glob('*.spec'):
        spec_file.unlink()
    
    print("✓ Cleaned build directories")

def create_icons():
    """Create placeholder icons"""
    icons_dir = Path("icons")
    icons_dir.mkdir(exist_ok=True)
    
    # Create empty icon files as placeholders
    with open("icons/app_icon.ico", "wb") as f:
        f.write(b"")  # Empty ICO file
    
    with open("icons/app_icon.png", "wb") as f:
        f.write(b"")  # Empty PNG file
    
    print("✓ Created application icon placeholders")

def simple_build():
    """Simple direct build - most reliable method"""
    print("\n🔨 Building application (simple method)...")
    
    # Determine platform
    if sys.platform == 'win32':
        exe_name = 'BreastCancerRiskAnalyzer.exe'
        icon_arg = '--icon=icons/app_icon.ico'
        console_arg = '--windowed'
    else:
        exe_name = 'breast-cancer-risk-analyzer'
        icon_arg = '--icon=icons/app_icon.png'
        console_arg = '--noconsole'
    
    # Build command
    cmd = [
        sys.executable, '-m', 'PyInstaller',
        '--name=' + exe_name.replace('.exe', ''),
        '--onefile',
        console_arg,
        icon_arg,
        '--add-data=genetic_analyzer.py:.',
        '--add-data=report_generator.py:.',
        '--add-data=icons:icons',
        '--hidden-import=PySide6',
        '--hidden-import=PySide6.QtCore',
        '--hidden-import=PySide6.QtGui',
        '--hidden-import=PySide6.QtWidgets',
        '--hidden-import=matplotlib',
        '--hidden-import=matplotlib.backends.backend_qt5agg',
        '--hidden-import=matplotlib.backends.backend_qtagg',
        '--hidden-import=reportlab',
        '--hidden-import=numpy',
        '--hidden-import=seaborn',
        '--clean',
        'main.py'
    ]
    
    print(f"Running: {' '.join(cmd)}")
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    if result.returncode != 0:
        print(f"❌ Build failed:")
        print(f"Stderr: {result.stderr[:500]}")
        return False
    
    print("\n✅ Build successful!")
    
    # Make executable on Linux
    if sys.platform.startswith('linux'):
        exe_path = Path("dist") / exe_name
        if exe_path.exists():
            os.chmod(exe_path, 0o755)
            print("✓ Made executable")
    
    return True

def verify_build():
    """Verify the build was successful"""
    print("\n🔍 Verifying build...")
    
    if sys.platform == 'win32':
        exe_name = 'BreastCancerRiskAnalyzer.exe'
    else:
        exe_name = 'breast-cancer-risk-analyzer'
    
    exe_path = Path("dist") / exe_name
    
    if not exe_path.exists():
        print(f"❌ Executable not found: {exe_path}")
        return False
    
    size = exe_path.stat().st_size
    print(f"✓ Executable created: {exe_path}")
    print(f"✓ File size: {size:,} bytes")
    
    return True

def create_installers():
    """Create platform-specific installers"""
    print("\n📦 Creating installers...")
    
    if sys.platform.startswith('linux'):
        create_linux_installer()
    elif sys.platform == 'win32':
        create_windows_installer()
    
    print("✓ Installers created")

def create_linux_installer():
    """Create Linux installer script"""
    installer = '''#!/bin/bash
# Breast Cancer Genetic Risk Analyzer - Linux Installer

set -e

echo "=========================================="
echo "Breast Cancer Genetic Risk Analyzer"
echo "Installation Script"
echo "=========================================="
echo ""

# Check if running as root
if [ "$EUID" -ne 0 ]; then 
    echo "Please run this script as root or with sudo:"
    echo "  sudo ./install_linux.sh"
    exit 1
fi

# Check if executable exists
EXECUTABLE="dist/breast-cancer-risk-analyzer"
if [ ! -f "$EXECUTABLE" ]; then
    echo "Error: Executable not found at $EXECUTABLE"
    echo "Please build the application first."
    exit 1
fi

echo "Installing to /usr/local/bin..."
cp -v "$EXECUTABLE" /usr/local/bin/
chmod 755 /usr/local/bin/breast-cancer-risk-analyzer

echo ""
echo "✅ Installation complete!"
echo ""
echo "You can now run the application by typing:"
echo "  breast-cancer-risk-analyzer"
echo ""
echo "Or from the terminal:"
echo "  breast-cancer-risk-analyzer &"
echo ""
'''
    
    with open('install_linux.sh', 'w') as f:
        f.write(installer)
    
    os.chmod('install_linux.sh', 0o755)
    print("✓ Created Linux installer: install_linux.sh")

def create_windows_installer():
    """Create Windows installer script"""
    installer = '''@echo off
echo ==========================================
echo Breast Cancer Genetic Risk Analyzer
echo Installation Script
echo ==========================================
echo.

REM Check for executable
set EXECUTABLE=dist\\BreastCancerRiskAnalyzer.exe
if not exist "%EXECUTABLE%" (
    echo Error: Executable not found at %EXECUTABLE%
    echo Please build the application first.
    pause
    exit /b 1
)

REM Create installation directory
set INSTALL_DIR=%USERPROFILE%\\Desktop\\BreastCancerAnalyzer
echo Installing to: %INSTALL_DIR%
echo.

REM Copy files
if not exist "%INSTALL_DIR%" mkdir "%INSTALL_DIR%"
copy "%EXECUTABLE%" "%INSTALL_DIR%\\"

echo.
echo ✅ Installation complete!
echo.
echo The application has been installed to:
echo   %INSTALL_DIR%
echo.
echo You can run it by double-clicking:
echo   BreastCancerRiskAnalyzer.exe
echo.
pause
'''
    
    with open('install_windows.bat', 'w') as f:
        f.write(installer)
    
    print("✓ Created Windows installer: install_windows.bat")

def main():
    """Main build function"""
    print("=" * 60)
    print("Breast Cancer Genetic Risk Analyzer - Build System")
    print("=" * 60)
    
    # Check dependencies with better detection
    print("\n🔍 Checking dependencies...")
    
    # List of packages to check
    packages = {
        'PySide6': 'PySide6',
        'matplotlib': 'matplotlib',
        'reportlab': 'reportlab', 
        'numpy': 'numpy',
        'pyinstaller': 'PyInstaller'  # Note: module is PyInstaller
    }
    
    missing = []
    for display_name, import_name in packages.items():
        try:
            __import__(import_name)
            print(f"  ✓ {display_name}")
        except ImportError:
            missing.append(display_name)
            print(f"  ✗ {display_name}")
    
    if missing:
        print(f"\n⚠ Missing: {', '.join(missing)}")
        print("Attempting to install missing packages...")
        
        # Try to install missing packages
        try:
            subprocess.check_call([sys.executable, '-m', 'pip', 'install'] + missing)
            print("✓ Installed missing packages")
        except:
            print(f"❌ Could not install packages automatically")
            print(f"Please install manually: pip install {' '.join(missing)}")
            return
    
    # Clean previous builds
    clean_build_dirs()
    
    # Create icons directory
    Path("icons").mkdir(exist_ok=True)
    create_icons()
    
    # Build application
    print("\n" + "=" * 60)
    success = simple_build()
    
    if success:
        # Verify build
        if verify_build():
            # Create installers
            create_installers()
            
            print("\n" + "=" * 60)
            print("✅ BUILD SUCCESSFUL!")
            print("=" * 60)
            print("\n📁 Output:")
            if sys.platform == 'win32':
                print("  Executable: dist/BreastCancerRiskAnalyzer.exe")
                print("  Installer: install_windows.bat")
            else:
                print("  Executable: dist/breast-cancer-risk-analyzer")
                print("  Installer: install_linux.sh")
            
            print("\n🚀 To run the application:")
            if sys.platform == 'win32':
                print("  Double-click: dist/BreastCancerRiskAnalyzer.exe")
                print("  Or run: dist\\BreastCancerRiskAnalyzer.exe")
            else:
                print("  ./dist/breast-cancer-risk-analyzer")
            
            print("\n💻 For system-wide installation:")
            if sys.platform == 'win32':
                print("  Run: install_windows.bat")
            else:
                print("  sudo ./install_linux.sh")
    else:
        print("\n" + "=" * 60)
        print("❌ BUILD FAILED")
        print("=" * 60)
        print("\n💡 Troubleshooting:")
        print("1. Try building manually:")
        print("   pyinstaller --onefile --noconsole main.py")
        print("2. Check disk space")
        print("3. Make sure all files are in the same directory:")
        print("   - main.py")
        print("   - main_window.py") 
        print("   - genetic_analyzer.py")
        print("   - report_generator.py")
    
    print("=" * 60)

if __name__ == "__main__":
    main()