#!/usr/bin/env python3
"""
Setup FFmpeg binary - more reliable than bash script
"""
import os
import sys
import urllib.request
import tarfile
import shutil
from pathlib import Path

def setup_ffmpeg():
    """Download and setup FFmpeg static binary"""
    
    print("🔧 Setting up FFmpeg...")
    
    # Create bin directory
    bin_dir = Path('bin')
    bin_dir.mkdir(exist_ok=True)
    
    # Check if already installed
    ffmpeg_bin = bin_dir / 'ffmpeg'
    if ffmpeg_bin.exists():
        print(f"✅ FFmpeg already exists: {ffmpeg_bin}")
        return True
    
    # Download URL
    url = "https://johnvansickle.com/ffmpeg/releases/ffmpeg-release-amd64-static.tar.xz"
    tar_path = "/tmp/ffmpeg.tar.xz"
    
    try:
        # Download
        print(f"📥 Downloading from {url}...")
        urllib.request.urlretrieve(url, tar_path)
        print(f"✅ Downloaded: {os.path.getsize(tar_path) / 1024 / 1024:.1f}MB")
        
        # Extract
        print("📦 Extracting...")
        with tarfile.open(tar_path, 'r:xz') as tar:
            tar.extractall('/tmp')
        
        # Find extracted directory
        tmp_dir = Path('/tmp')
        ffmpeg_dirs = list(tmp_dir.glob('ffmpeg-*-amd64-static'))
        
        if not ffmpeg_dirs:
            print("❌ Could not find extracted FFmpeg directory")
            return False
        
        ffmpeg_dir = ffmpeg_dirs[0]
        print(f"📂 Found: {ffmpeg_dir}")
        
        # Copy binaries
        for binary in ['ffmpeg', 'ffprobe']:
            src = ffmpeg_dir / binary
            dst = bin_dir / binary
            
            if src.exists():
                shutil.copy2(src, dst)
                dst.chmod(0o755)  # Make executable
                print(f"✅ Installed: {dst}")
            else:
                print(f"⚠️  Not found: {src}")
        
        # Cleanup
        os.remove(tar_path)
        shutil.rmtree(ffmpeg_dir)
        
        # Test
        if ffmpeg_bin.exists():
            import subprocess
            result = subprocess.run([str(ffmpeg_bin), '-version'], 
                                   capture_output=True, text=True)
            version = result.stdout.split('\n')[0]
            print(f"✅ FFmpeg ready: {version}")
            return True
        else:
            print("❌ FFmpeg binary not found after installation")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    success = setup_ffmpeg()
    sys.exit(0 if success else 1)
