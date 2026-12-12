#!/usr/bin/env python3
"""
Setup FFmpeg binary - fallback to multiple sources
"""
import os
import sys
import urllib.request
import tarfile
import shutil
import subprocess
from pathlib import Path

def download_with_progress(url, dest):
    """Download file with progress"""
    print(f"📥 Downloading from {url}...")
    try:
        urllib.request.urlretrieve(url, dest)
        size_mb = os.path.getsize(dest) / 1024 / 1024
        print(f"✅ Downloaded: {size_mb:.1f}MB")
        return True
    except Exception as e:
        print(f"❌ Download failed: {e}")
        return False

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
        # Test it
        try:
            result = subprocess.run([str(ffmpeg_bin), '-version'], 
                                   capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                print(f"✅ FFmpeg working: {result.stdout.split()[2]}")
                return True
        except:
            print("⚠️  Existing FFmpeg broken, re-downloading...")
            os.remove(ffmpeg_bin)
    
    # Try multiple sources
    sources = [
        {
            'name': 'johnvansickle.com',
            'url': 'https://johnvansickle.com/ffmpeg/releases/ffmpeg-release-amd64-static.tar.xz',
            'extract': 'tar'
        },
        {
            'name': 'github.com (eugeneware)',
            'url': 'https://github.com/eugeneware/ffmpeg-static/releases/download/b6.0/ffmpeg-linux-x64',
            'extract': 'direct',
            'binary': 'ffmpeg'
        },
        {
            'name': 'github.com (eugeneware) - ffprobe',
            'url': 'https://github.com/eugeneware/ffmpeg-static/releases/download/b6.0/ffprobe-linux-x64',
            'extract': 'direct',
            'binary': 'ffprobe'
        }
    ]
    
    for source in sources:
        print(f"\n🌐 Trying source: {source['name']}")
        
        if source['extract'] == 'direct':
            # Direct binary download
            binary_name = source['binary']
            dest = bin_dir / binary_name
            
            if download_with_progress(source['url'], str(dest)):
                dest.chmod(0o755)
                print(f"✅ Installed: {dest}")
                
                # Test
                try:
                    result = subprocess.run([str(dest), '-version'], 
                                           capture_output=True, text=True, timeout=5)
                    if result.returncode == 0:
                        print(f"✅ {binary_name} working!")
                        continue
                except Exception as e:
                    print(f"❌ {binary_name} test failed: {e}")
                    os.remove(dest)
            
        elif source['extract'] == 'tar':
            # Tar archive download
            tar_path = "/tmp/ffmpeg.tar.xz"
            
            if not download_with_progress(source['url'], tar_path):
                continue
            
            try:
                # Extract
                print("📦 Extracting...")
                with tarfile.open(tar_path, 'r:xz') as tar:
                    tar.extractall('/tmp')
                
                # Find extracted directory
                tmp_dir = Path('/tmp')
                ffmpeg_dirs = list(tmp_dir.glob('ffmpeg-*-amd64-static'))
                
                if not ffmpeg_dirs:
                    print("❌ Could not find extracted FFmpeg directory")
                    continue
                
                ffmpeg_dir = ffmpeg_dirs[0]
                print(f"📂 Found: {ffmpeg_dir}")
                
                # Copy binaries
                success = True
                for binary in ['ffmpeg', 'ffprobe']:
                    src = ffmpeg_dir / binary
                    dst = bin_dir / binary
                    
                    if src.exists():
                        shutil.copy2(src, dst)
                        dst.chmod(0o755)
                        print(f"✅ Installed: {dst}")
                    else:
                        print(f"❌ Not found: {src}")
                        success = False
                
                # Cleanup
                os.remove(tar_path)
                shutil.rmtree(ffmpeg_dir)
                
                if success:
                    # Test
                    try:
                        result = subprocess.run([str(ffmpeg_bin), '-version'], 
                                               capture_output=True, text=True, timeout=5)
                        if result.returncode == 0:
                            version = result.stdout.split('\n')[0]
                            print(f"✅ FFmpeg ready: {version}")
                            return True
                    except Exception as e:
                        print(f"❌ FFmpeg test failed: {e}")
                        
            except Exception as e:
                print(f"❌ Error: {e}")
                import traceback
                traceback.print_exc()
    
    # Check if we have at least ffmpeg
    if ffmpeg_bin.exists():
        print("✅ FFmpeg binary exists, proceeding...")
        return True
    
    print("❌ All sources failed!")
    return False

if __name__ == '__main__':
    success = setup_ffmpeg()
    sys.exit(0 if success else 1)
