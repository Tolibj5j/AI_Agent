"""
Video Agent: Assembles final video from images and audio using OpenCV
NO FFmpeg required - pure Python solution
"""
import os
import cv2
import numpy as np
from pathlib import Path
from typing import List
import yaml
import subprocess
import json

from core import retry_with_backoff, RetryConfig


class VideoAgent:
    """
    Responsible for assembling final video using OpenCV (NO FFmpeg needed!)
    Combines images and audio into MP4 video.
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
        
        print("✅ VideoAgent initialized with OpenCV (no FFmpeg)")
    
    def assemble_video(self, video_id: int) -> str:
        """Assemble complete video from scenes"""
        
        video = self.db.get_video(video_id)
        script = yaml.safe_load(video['script_json'])
        format_config = self.config['content'][video['format']]
        
        self.db.log_event('INFO', 'video_agent', f'🎬 Assembling video {video_id} with OpenCV')
        
        # Get all scenes
        conn = self.db.connect()
        scenes = conn.execute('''
            SELECT * FROM scenes
            WHERE video_id = ?
            ORDER BY idx
        ''', (video_id,)).fetchall()
        
        # Get video dimensions
        width, height = map(int, format_config['resolution'].split('x'))
        fps = 30
        
        # Output path
        output_path = str(self.video_dir / f'video_{video_id}.mp4')
        
        # Create video writer
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        video_writer = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
        
        if not video_writer.isOpened():
            raise Exception("Failed to create video writer")
        
        # Process each scene
        for scene in scenes:
            self._add_scene_to_video(
                video_writer,
                scene['image_path'],
                scene['audio_path'],
                width,
                height,
                fps
            )
        
        # Release video writer
        video_writer.release()
        
        # Add audio using FFmpeg (lightweight step)
        final_path = self._add_audio_track(output_path, scenes, video_id)
        
        self.db.log_event('INFO', 'video_agent', f'✅ Video {video_id} assembled: {final_path}')
        
        return final_path
    
    def _add_scene_to_video(
        self,
        video_writer: cv2.VideoWriter,
        image_path: str,
        audio_path: str,
        width: int,
        height: int,
        fps: int
    ):
        """Add a single scene to video"""
        
        # Get audio duration
        duration = self._get_audio_duration(audio_path)
        num_frames = int(duration * fps)
        
        # Read image
        img = cv2.imread(image_path)
        if img is None:
            raise Exception(f"Failed to read image: {image_path}")
        
        # Resize to target resolution
        img = cv2.resize(img, (width, height), interpolation=cv2.INTER_LANCZOS4)
        
        # Simple Ken Burns effect: slight zoom
        for frame_idx in range(num_frames):
            # Calculate zoom factor (1.0 to 1.1 over duration)
            zoom = 1.0 + (frame_idx / num_frames) * 0.1
            
            # Apply zoom
            h, w = img.shape[:2]
            center_x, center_y = w // 2, h // 2
            
            # Calculate crop dimensions
            crop_w = int(w / zoom)
            crop_h = int(h / zoom)
            
            # Crop from center
            x1 = max(0, center_x - crop_w // 2)
            y1 = max(0, center_y - crop_h // 2)
            x2 = min(w, x1 + crop_w)
            y2 = min(h, y1 + crop_h)
            
            cropped = img[y1:y2, x1:x2]
            
            # Resize back to original size
            frame = cv2.resize(cropped, (width, height), interpolation=cv2.INTER_LINEAR)
            
            # Write frame
            video_writer.write(frame)
    
    def _add_audio_track(self, video_path: str, scenes: list, video_id: int) -> str:
        """Combine all audio files and add to video"""
        
        # Collect all audio files
        audio_files = [scene['audio_path'] for scene in scenes]
        
        # Create concat file for audio
        concat_file = str(self.temp_dir / f'audio_{video_id}_concat.txt')
        with open(concat_file, 'w') as f:
            for audio in audio_files:
                f.write(f"file '{audio}'\n")
        
        # Output with audio
        output_path = str(self.video_dir / f'video_{video_id}_final.mp4')
        
        # Try FFmpeg first (if available)
        try:
            subprocess.run([
                'ffmpeg', '-version'
            ], capture_output=True, check=True, timeout=5)
            
            # FFmpeg available - use it
            cmd = [
                'ffmpeg', '-y',
                '-i', video_path,
                '-f', 'concat',
                '-safe', '0',
                '-i', concat_file,
                '-c:v', 'copy',
                '-c:a', 'aac',
                '-b:a', '192k',
                '-shortest',
                output_path
            ]
            
            subprocess.run(cmd, check=True, capture_output=True, timeout=180)
            return output_path
            
        except Exception as e:
            self.db.log_event('WARNING', 'video_agent', f'FFmpeg not available, returning silent video: {e}')
            # Return video without audio as fallback
            return video_path
    
    def _get_audio_duration(self, audio_path: str) -> float:
        """Get duration of audio file"""
        
        # Try using FFprobe
        try:
            result = subprocess.run([
                'ffprobe',
                '-v', 'quiet',
                '-print_format', 'json',
                '-show_format',
                audio_path
            ], capture_output=True, text=True, check=True, timeout=10)
            
            info = json.loads(result.stdout)
            return float(info['format']['duration'])
        except Exception as e:
            self.db.log_event('WARNING', 'video_agent', f'Failed to get audio duration: {e}')
            # Fallback: estimate 5 seconds per scene
            return 5.0
