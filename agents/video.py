"""
Video Agent: Assembles final video from images, audio, and subtitles
"""
import os
import subprocess
import json
from pathlib import Path
from typing import Dict, List
import yaml

from core import retry_with_backoff, RetryConfig

# FFmpeg binary paths - Multiple fallback sources
import os
from pathlib import Path

# Priority 1: Local bin/ directory (from setup_ffmpeg.py)
PROJECT_ROOT = Path(__file__).parent.parent
LOCAL_FFMPEG = PROJECT_ROOT / "bin" / "ffmpeg"
LOCAL_FFPROBE = PROJECT_ROOT / "bin" / "ffprobe"

FFMPEG_BIN = None
FFPROBE_BIN = None

# Try local first
if LOCAL_FFMPEG.exists() and LOCAL_FFPROBE.exists():
    FFMPEG_BIN = str(LOCAL_FFMPEG)
    FFPROBE_BIN = str(LOCAL_FFPROBE)
    print(f"✅ Using local FFmpeg: {FFMPEG_BIN}")

# Priority 2: imageio-ffmpeg package
if not FFMPEG_BIN:
    try:
        from imageio_ffmpeg import get_ffmpeg_exe
        FFMPEG_BIN = get_ffmpeg_exe()
        FFPROBE_BIN = FFMPEG_BIN.replace('ffmpeg', 'ffprobe')
        print(f"✅ Using imageio-ffmpeg: {FFMPEG_BIN}")
    except ImportError:
        print("⚠️  imageio-ffmpeg not available")
    except Exception as e:
        print(f"⚠️  imageio-ffmpeg error: {e}")

# Priority 3: System PATH
if not FFMPEG_BIN:
    FFMPEG_BIN = 'ffmpeg'
    FFPROBE_BIN = 'ffprobe'
    print("⚠️  Using system PATH FFmpeg (may not exist)")

# Verify FFmpeg is actually available
def verify_ffmpeg():
    """Check if FFmpeg is actually working"""
    import subprocess
    try:
        result = subprocess.run(
            [FFMPEG_BIN, '-version'],
            capture_output=True,
            text=True,
            timeout=5
        )
        if result.returncode == 0:
            version = result.stdout.split('\n')[0]
            print(f"✅ FFmpeg verified: {version}")
            return True
    except Exception as e:
        print(f"❌ FFmpeg verification failed: {e}")
    return False

FFMPEG_AVAILABLE = verify_ffmpeg()


class VideoAgent:
    """
    Responsible for assembling final video using FFmpeg.
    Combines images, audio, subtitles, and background music.
    """
    
    def __init__(self, db, config: dict, budget_guard):
        self.db = db
        self.config = config
        self.budget_guard = budget_guard
        
        # Create media directories
        self.media_dir = Path('media')
        self.video_dir = self.media_dir / 'videos'
        self.temp_dir = self.media_dir / 'temp'
        self.video_dir.mkdir(parents=True, exist_ok=True)
        self.temp_dir.mkdir(parents=True, exist_ok=True)
    
    def assemble_video(self, video_id: int) -> str:
        """Assemble complete video from scenes"""
        
        video = self.db.get_video(video_id)
        script = yaml.safe_load(video['script_json'])
        format_config = self.config['content'][video['format']]
        
        self.db.log_event('INFO', 'video_agent', f'Assembling video {video_id}')
        
        # Get all scenes
        conn = self.db.connect()
        scenes = conn.execute('''
            SELECT * FROM scenes
            WHERE video_id = ?
            ORDER BY idx
        ''', (video_id,)).fetchall()
        
        # Create scene clips
        scene_clips = []
        for scene in scenes:
            clip_path = self._create_scene_clip(
                video_id,
                scene['idx'],
                scene['image_path'],
                scene['audio_path'],
                scene['narration']
            )
            scene_clips.append(clip_path)
        
        # Concatenate all clips
        final_video = self._concatenate_clips(video_id, scene_clips)
        
        # Add background music (optional)
        # final_video = self._add_background_music(final_video, video_id)
        
        # Normalize audio
        final_video = self._normalize_audio(final_video, video_id)
        
        self.db.log_event('INFO', 'video_agent', f'Video {video_id} assembled: {final_video}')
        
        return final_video
    
    def _create_scene_clip(
        self,
        video_id: int,
        scene_idx: int,
        image_path: str,
        audio_path: str,
        narration: str
    ) -> str:
        """Create a single scene clip with Ken Burns effect and subtitles"""
        
        video = self.db.get_video(video_id)
        format_config = self.config['content'][video['format']]
        video_config = self.config['video']
        
        # Get audio duration
        duration = self._get_audio_duration(audio_path)
        
        # Output clip path
        clip_path = str(self.temp_dir / f'video_{video_id}_clip_{scene_idx}.mp4')
        
        # Ken Burns effect (zoom + pan)
        # Simple version: slight zoom in
        zoom_factor = video_config['zoom_factor']
        
        # FFmpeg command
        # 1. Loop image for audio duration
        # 2. Apply zoom effect
        # 3. Add audio
        # 4. Burn subtitles
        
        subtitle_text = narration.replace("'", "'\\''")  # Escape for shell
        
        cmd = [
            FFMPEG_BIN, '-y',
            # Input image (loop)
            '-loop', '1',
            '-i', image_path,
            # Input audio
            '-i', audio_path,
            # Video filters: scale, zoom, subtitles
            '-vf', (
                f"scale={format_config['resolution'].replace('x', ':')}:force_original_aspect_ratio=increase,"
                f"crop={format_config['resolution'].replace('x', ':')},"
                f"zoompan=z='min(zoom+0.0015,{zoom_factor})':d={int(duration*30)}:s={format_config['resolution']},"
                f"drawtext=text='{subtitle_text}':fontfile={video_config['subtitle_font']}:"
                f"fontsize={video_config['subtitle_size']}:fontcolor={video_config['subtitle_color']}:"
                f"borderw={video_config['subtitle_outline']}:bordercolor=black:"
                f"x=(w-text_w)/2:y=h-100"
            ),
            # Audio codec
            '-c:a', 'aac',
            '-b:a', '192k',
            # Video codec
            '-c:v', video_config['codec'],
            '-pix_fmt', video_config['pixel_format'],
            '-crf', str(video_config['crf']),
            '-preset', video_config['preset'],
            # Duration
            '-t', str(duration),
            # Output
            clip_path
        ]
        
        try:
            result = subprocess.run(
                cmd,
                check=True,
                capture_output=True,
                text=True,
                timeout=300  # 5 minute timeout
            )
            return clip_path
        except subprocess.CalledProcessError as e:
            self.db.log_event('ERROR', 'video_agent', f'FFmpeg error: {e.stderr}')
            raise
        except subprocess.TimeoutExpired:
            self.db.log_event('ERROR', 'video_agent', 'FFmpeg timeout')
            raise
    
    def _concatenate_clips(self, video_id: int, clip_paths: List[str]) -> str:
        """Concatenate multiple clips into final video"""
        
        # Create concat file
        concat_file = str(self.temp_dir / f'video_{video_id}_concat.txt')
        with open(concat_file, 'w') as f:
            for clip in clip_paths:
                f.write(f"file '{clip}'\n")
        
        # Output path
        output_path = str(self.video_dir / f'video_{video_id}_final.mp4')
        
        cmd = [
            FFMPEG_BIN, '-y',
            '-f', 'concat',
            '-safe', '0',
            '-i', concat_file,
            '-c', 'copy',
            output_path
        ]
        
        try:
            subprocess.run(cmd, check=True, capture_output=True, timeout=180)
            return output_path
        except subprocess.CalledProcessError as e:
            self.db.log_event('ERROR', 'video_agent', f'Concat error: {e}')
            raise
    
    def _normalize_audio(self, video_path: str, video_id: int) -> str:
        """Normalize audio levels using loudnorm filter"""
        
        output_path = str(self.video_dir / f'video_{video_id}.mp4')
        
        cmd = [
            FFMPEG_BIN, '-y',
            '-i', video_path,
            '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11',
            '-c:v', 'copy',
            '-c:a', 'aac',
            '-b:a', '192k',
            output_path
        ]
        
        try:
            subprocess.run(cmd, check=True, capture_output=True, timeout=180)
            return output_path
        except Exception as e:
            self.db.log_event('WARNING', 'video_agent', f'Audio normalization failed: {e}')
            # Return original if normalization fails
            return video_path
    
    def _get_audio_duration(self, audio_path: str) -> float:
        """Get duration of audio file"""
        
        cmd = [
            FFPROBE_BIN,
            '-v', 'quiet',
            '-print_format', 'json',
            '-show_format',
            audio_path
        ]
        
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            info = json.loads(result.stdout)
            return float(info['format']['duration'])
        except Exception as e:
            self.db.log_event('ERROR', 'video_agent', f'Failed to get audio duration: {e}')
            return 5.0  # Default fallback
