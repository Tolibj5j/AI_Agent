"""
FFmpeg Windows Auto-Installer
Automatically downloads and installs FFmpeg on Windows
"""
import os
import sys
import urllib.request
import zipfile
import shutil
from pathlib import Path

print("=" * 60)
print("  FFmpeg Windows Auto-Installer")
print("=" * 60)
print()

# Configuration
FFMPEG_URL = "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip"
DOWNLOAD_PATH = "ffmpeg-essentials.zip"
EXTRACT_PATH = "C:\\ffmpeg"
BIN_PATH = os.path.join(EXTRACT_PATH, "bin")

def download_ffmpeg():
    """Download FFmpeg ZIP file"""
    print("[1/4] Downloading FFmpeg...")
    print(f"      URL: {FFMPEG_URL}")
    print(f"      Size: ~80 MB")
    print()
    
    try:
        def progress(block_num, block_size, total_size):
            downloaded = block_num * block_size
            percent = min(100, downloaded * 100 / total_size)
            bar_length = 40
            filled = int(bar_length * percent / 100)
            bar = '█' * filled + '-' * (bar_length - filled)
            print(f'\r      [{bar}] {percent:.1f}%', end='', flush=True)
        
        urllib.request.urlretrieve(FFMPEG_URL, DOWNLOAD_PATH, progress)
        print()
        print("      ✅ Download complete!")
        return True
    except Exception as e:
        print(f"\n      ❌ Error: {e}")
        return False

def extract_ffmpeg():
    """Extract FFmpeg ZIP"""
    print()
    print("[2/4] Extracting FFmpeg...")
    print(f"      To: {EXTRACT_PATH}")
    
    try:
        # Create directory
        os.makedirs(EXTRACT_PATH, exist_ok=True)
        
        # Extract
        with zipfile.ZipFile(DOWNLOAD_PATH, 'r') as zip_ref:
            # Get the root folder name (e.g., ffmpeg-7.0.2-essentials_build)
            root_folder = zip_ref.namelist()[0].split('/')[0]
            
            # Extract all
            zip_ref.extractall(EXTRACT_PATH)
            
            # Move files from subfolder to C:\ffmpeg\
            subfolder = os.path.join(EXTRACT_PATH, root_folder)
            for item in os.listdir(subfolder):
                src = os.path.join(subfolder, item)
                dst = os.path.join(EXTRACT_PATH, item)
                if os.path.exists(dst):
                    if os.path.isdir(dst):
                        shutil.rmtree(dst)
                    else:
                        os.remove(dst)
                shutil.move(src, dst)
            
            # Remove empty subfolder
            os.rmdir(subfolder)
        
        print("      ✅ Extraction complete!")
        return True
    except Exception as e:
        print(f"      ❌ Error: {e}")
        return False

def add_to_path():
    """Add FFmpeg to PATH"""
    print()
    print("[3/4] Adding to PATH...")
    print(f"      Path: {BIN_PATH}")
    
    try:
        import winreg
        
        # Open registry
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            'Environment',
            0,
            winreg.KEY_ALL_ACCESS
        )
        
        # Get current PATH
        try:
            current_path, _ = winreg.QueryValueEx(key, 'Path')
        except WindowsError:
            current_path = ''
        
        # Check if already in PATH
        if BIN_PATH.lower() in current_path.lower():
            print("      ℹ  Already in PATH, skipping")
            winreg.CloseKey(key)
            return True
        
        # Add to PATH
        new_path = current_path + ';' + BIN_PATH if current_path else BIN_PATH
        winreg.SetValueEx(key, 'Path', 0, winreg.REG_EXPAND_SZ, new_path)
        winreg.CloseKey(key)
        
        # Broadcast change
        import ctypes
        HWND_BROADCAST = 0xFFFF
        WM_SETTINGCHANGE = 0x001A
        SMTO_ABORTIFHUNG = 0x0002
        result = ctypes.c_long()
        ctypes.windll.user32.SendMessageTimeoutW(
            HWND_BROADCAST, WM_SETTINGCHANGE, 0, 'Environment',
            SMTO_ABORTIFHUNG, 5000, ctypes.byref(result)
        )
        
        print("      ✅ Added to PATH!")
        return True
    except Exception as e:
        print(f"      ❌ Error: {e}")
        print()
        print("      ℹ  Manual PATH setup required:")
        print(f"         1. Start > 'Environment Variables'")
        print(f"         2. User variables > Path > Edit")
        print(f"         3. New > {BIN_PATH}")
        print(f"         4. OK > OK > OK")
        return False

def test_ffmpeg():
    """Test FFmpeg installation"""
    print()
    print("[4/4] Testing FFmpeg...")
    
    try:
        # Add to current process PATH
        os.environ['PATH'] = BIN_PATH + os.pathsep + os.environ['PATH']
        
        # Test
        import subprocess
        result = subprocess.run(
            ['ffmpeg', '-version'],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        if result.returncode == 0:
            # Get version
            version = result.stdout.split('\n')[0]
            print(f"      ✅ {version}")
            return True
        else:
            print("      ❌ FFmpeg not working")
            return False
    except Exception as e:
        print(f"      ❌ Error: {e}")
        print()
        print("      ℹ  Please restart CMD/Terminal and try:")
        print("         ffmpeg -version")
        return False

def cleanup():
    """Clean up downloaded ZIP"""
    try:
        if os.path.exists(DOWNLOAD_PATH):
            os.remove(DOWNLOAD_PATH)
            print()
            print("      🗑  Cleaned up temporary files")
    except:
        pass

def main():
    """Main installation flow"""
    
    # Check if already installed
    try:
        import subprocess
        result = subprocess.run(['ffmpeg', '-version'], capture_output=True, timeout=2)
        if result.returncode == 0:
            print("✅ FFmpeg already installed!")
            print()
            version = result.stdout.decode('utf-8').split('\n')[0]
            print(f"   {version}")
            print()
            print("=" * 60)
            input("Press Enter to exit...")
            return
    except:
        pass
    
    # Install
    print("Starting installation...")
    print()
    
    success = True
    
    # Download
    if not download_ffmpeg():
        success = False
    
    # Extract
    if success and not extract_ffmpeg():
        success = False
    
    # Add to PATH
    if success:
        add_to_path()
    
    # Test
    if success:
        test_ffmpeg()
    
    # Cleanup
    cleanup()
    
    # Summary
    print()
    print("=" * 60)
    if success:
        print("✅ INSTALLATION COMPLETE!")
        print()
        print("FFmpeg installed to:", EXTRACT_PATH)
        print()
        print("⚠️  IMPORTANT:")
        print("   Close this window and open a NEW CMD/Terminal")
        print("   Then test: ffmpeg -version")
    else:
        print("❌ INSTALLATION FAILED!")
        print()
        print("Manual installation:")
        print("1. Download:", FFMPEG_URL)
        print("2. Extract to: C:\\ffmpeg\\")
        print("3. Add to PATH: C:\\ffmpeg\\bin")
    print("=" * 60)
    print()
    
    input("Press Enter to exit...")

if __name__ == "__main__":
    main()
