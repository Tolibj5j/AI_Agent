#!/usr/bin/env python3
"""
Test FFmpeg availability
"""
import subprocess
from pathlib import Path

def test_ffmpeg():
    """Test if FFmpeg is available"""
    
    # Check local binary
    local_ffmpeg = Path("bin/ffmpeg")
    if local_ffmpeg.exists():
        print(f"✅ Local FFmpeg found: {local_ffmpeg}")
        
        # Test version
        try:
            result = subprocess.run(
                [str(local_ffmpeg), "-version"],
                capture_output=True,
                text=True,
                timeout=5
            )
            print(f"📦 Version: {result.stdout.split()[2]}")
            return True
        except Exception as e:
            print(f"❌ Error testing local FFmpeg: {e}")
    
    # Check imageio-ffmpeg
    try:
        from imageio_ffmpeg import get_ffmpeg_exe
        ffmpeg_path = get_ffmpeg_exe()
        print(f"✅ imageio-ffmpeg found: {ffmpeg_path}")
        
        result = subprocess.run(
            [ffmpeg_path, "-version"],
            capture_output=True,
            text=True,
            timeout=5
        )
        print(f"📦 Version: {result.stdout.split()[2]}")
        return True
    except ImportError:
        print("⚠️  imageio-ffmpeg not installed")
    except Exception as e:
        print(f"❌ Error with imageio-ffmpeg: {e}")
    
    # Check system PATH
    try:
        result = subprocess.run(
            ["ffmpeg", "-version"],
            capture_output=True,
            text=True,
            timeout=5
        )
        print(f"✅ System FFmpeg found")
        print(f"📦 Version: {result.stdout.split()[2]}")
        return True
    except FileNotFoundError:
        print("❌ FFmpeg not found in system PATH")
    except Exception as e:
        print(f"❌ Error with system FFmpeg: {e}")
    
    print("\n❌ FFmpeg NOT AVAILABLE!")
    return False

if __name__ == '__main__':
    test_ffmpeg()
