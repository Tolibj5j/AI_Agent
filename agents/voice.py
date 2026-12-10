"""
Voice Agent: Generates voice narration using TTS
"""
import os
from pathlib import Path
from typing import Dict

try:
    from google.cloud import texttospeech
    TTS_AVAILABLE = True
except ImportError:
    TTS_AVAILABLE = False

from core import retry_with_backoff, RetryConfig


class VoiceAgent:
    """
    Responsible for generating voice narration.
    Uses Google Cloud TTS (free tier).
    """
    
    def __init__(self, db, config: dict, budget_guard):
        self.db = db
        self.config = config
        self.budget_guard = budget_guard
        
        # Create media directory
        self.media_dir = Path('media')
        self.audio_dir = self.media_dir / 'audio'
        self.audio_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize TTS client (will use API key from environment)
        self.tts_available = False
        if TTS_AVAILABLE:
            try:
                self.tts_client = texttospeech.TextToSpeechClient()
                self.tts_available = True
            except Exception as e:
                self.db.log_event('WARNING', 'voice_agent', f'TTS client init failed: {e}')
        else:
            self.db.log_event('WARNING', 'voice_agent', 'TTS library not installed')
    
    @retry_with_backoff(RetryConfig(max_attempts=3))
    def generate_scene_audio(
        self,
        video_id: int,
        scene_idx: int,
        narration: str
    ) -> str:
        """Generate audio for a scene"""
        
        # Check budget
        char_count = len(narration)
        estimated_cost = char_count * 16 / 1_000_000  # $16 per 1M chars
        
        can_proceed, reason = self.budget_guard.can_proceed(estimated_cost)
        if not can_proceed:
            raise Exception(f"Budget limit: {reason}")
        
        audio_path = str(self.audio_dir / f'video_{video_id}_scene_{scene_idx}.mp3')
        
        if self.tts_available:
            # Use Google Cloud TTS
            audio_path = self._generate_with_google_tts(narration, audio_path)
        else:
            # Fallback: create silent audio
            self.db.log_event(
                'WARNING',
                'voice_agent',
                'TTS not available, creating silent audio placeholder'
            )
            audio_path = self._create_silent_audio(audio_path, duration=5.0)
        
        # Track cost
        self.budget_guard.track_cost(
            'google_tts',
            char_count,
            estimated_cost,
            video_id
        )
        
        self.db.log_event(
            'INFO',
            'voice_agent',
            f'Generated audio for video {video_id}, scene {scene_idx}'
        )
        
        return audio_path
    
    def _generate_with_google_tts(self, text: str, output_path: str) -> str:
        """Generate audio using Google Cloud TTS"""
        
        # Set up synthesis input
        synthesis_input = texttospeech.SynthesisInput(text=text)
        
        # Voice configuration
        voice = texttospeech.VoiceSelectionParams(
            language_code="en-US",
            name="en-US-Neural2-F",  # Consistent female voice
            ssml_gender=texttospeech.SsmlVoiceGender.FEMALE
        )
        
        # Audio configuration
        audio_config = texttospeech.AudioConfig(
            audio_encoding=texttospeech.AudioEncoding.MP3,
            speaking_rate=1.0,
            pitch=0.0
        )
        
        # Perform TTS
        response = self.tts_client.synthesize_speech(
            input=synthesis_input,
            voice=voice,
            audio_config=audio_config
        )
        
        # Save audio
        with open(output_path, 'wb') as out:
            out.write(response.audio_content)
        
        return output_path
    
    def _create_silent_audio(self, output_path: str, duration: float) -> str:
        """Create silent audio file (fallback)"""
        
        # Use FFmpeg to create silent audio
        import subprocess
        
        cmd = [
            'ffmpeg', '-y',
            '-f', 'lavfi',
            '-i', f'anullsrc=r=44100:cl=stereo',
            '-t', str(duration),
            '-c:a', 'libmp3lame',
            '-b:a', '128k',
            output_path
        ]
        
        try:
            subprocess.run(cmd, check=True, capture_output=True)
        except subprocess.CalledProcessError as e:
            self.db.log_event('ERROR', 'voice_agent', f'FFmpeg error: {e}')
            raise
        
        return output_path
    
    def validate_audio(self, audio_path: str) -> Dict:
        """Validate audio quality"""
        
        import subprocess
        
        # Use ffprobe to get audio info
        cmd = [
            'ffprobe',
            '-v', 'quiet',
            '-print_format', 'json',
            '-show_format',
            '-show_streams',
            audio_path
        ]
        
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            import json
            info = json.loads(result.stdout)
            
            # Extract audio stream info
            audio_stream = next(
                (s for s in info.get('streams', []) if s['codec_type'] == 'audio'),
                None
            )
            
            if not audio_stream:
                return {'valid': False, 'reason': 'No audio stream found'}
            
            duration = float(info['format'].get('duration', 0))
            
            if duration < 0.5:
                return {'valid': False, 'reason': 'Audio too short'}
            
            return {
                'valid': True,
                'duration': duration,
                'codec': audio_stream.get('codec_name'),
                'sample_rate': int(audio_stream.get('sample_rate', 0))
            }
            
        except Exception as e:
            self.db.log_event('ERROR', 'voice_agent', f'Audio validation error: {e}')
            return {'valid': False, 'reason': str(e)}
