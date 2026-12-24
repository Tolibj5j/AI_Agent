#!/usr/bin/env python3
"""
YouTube Kids Video Creator - MINIMAL VERSION
Bitta script - hammasi shu yerda!
"""
import os
import sys
from pathlib import Path
from datetime import datetime
import json
import requests
from io import BytesIO

# Google APIs
import google.generativeai as genai
from google.cloud import texttospeech

# Image/Video processing
from PIL import Image, ImageDraw, ImageFont
from moviepy.editor import ImageClip, AudioFileClip, concatenate_videoclips

# Telegram
from telegram import Bot
from telegram.error import TelegramError


class VideoCreator:
    """Simple video creator - no complexity!"""
    
    def __init__(self):
        # API Keys
        self.gemini_key = os.getenv('GEMINI_API_KEY')
        self.telegram_token = os.getenv('TELEGRAM_BOT_TOKEN')
        self.telegram_chat = os.getenv('TELEGRAM_CHAT_ID')
        
        if not self.gemini_key:
            raise Exception("GEMINI_API_KEY not set!")
        
        # Initialize Gemini
        genai.configure(api_key=self.gemini_key)
        self.model = genai.GenerativeModel('gemini-pro')
        
        # Initialize Telegram
        if self.telegram_token and self.telegram_chat:
            self.bot = Bot(token=self.telegram_token)
        else:
            self.bot = None
            print("⚠️  Telegram not configured")
        
        # Setup folders
        self.output_dir = Path('output')
        self.output_dir.mkdir(exist_ok=True)
        
        print("✅ VideoCreator initialized")
    
    def create_video(self, topic: str = None) -> str:
        """Create a complete video - all steps in one function!"""
        
        video_id = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        try:
            # Step 1: Generate script
            print(f"\n🎬 Creating video: {video_id}")
            print("📝 Step 1/5: Generating script...")
            script = self.generate_script(topic)
            print(f"   ✅ Title: {script['title']}")
            print(f"   ✅ Scenes: {len(script['scenes'])}")
            
            # Step 2: Create images
            print("🎨 Step 2/5: Creating images...")
            image_files = self.create_images(video_id, script)
            print(f"   ✅ Created {len(image_files)} images")
            
            # Step 3: Generate audio
            print("🎙️ Step 3/5: Generating audio...")
            audio_files = self.generate_audio(video_id, script)
            print(f"   ✅ Created {len(audio_files)} audio files")
            
            # Step 4: Assemble video
            print("🎬 Step 4/5: Assembling video...")
            video_path = self.assemble_video(video_id, script, image_files, audio_files)
            print(f"   ✅ Video saved: {video_path}")
            
            # Step 5: Send to Telegram
            print("📱 Step 5/5: Sending to Telegram...")
            if self.bot:
                self.send_telegram(video_path, script)
                print("   ✅ Sent to Telegram!")
            else:
                print("   ⚠️  Telegram disabled, skipping")
            
            print(f"\n✅ VIDEO TAYYOR: {video_path}\n")
            return video_path
            
        except Exception as e:
            print(f"\n❌ ERROR: {e}\n")
            raise
    
    def generate_script(self, topic: str = None) -> dict:
        """Generate video script using Gemini"""
        
        prompt = f"""
Generate a short kids story video script (30-45 seconds).

Topic: {topic if topic else "Random educational story for kids"}

Output JSON format:
{{
  "title": "Story title",
  "description": "Short description",
  "scenes": [
    {{
      "text": "Scene narration in English",
      "duration": 5
    }}
  ]
}}

Requirements:
- 3-5 scenes total
- Each scene 5-10 seconds
- Simple English for kids
- Educational and fun
- Total duration: 30-45 seconds

Output ONLY valid JSON, no markdown formatting.
"""
        
        response = self.model.generate_content(prompt)
        text = response.text.strip()
        
        # Remove markdown code blocks if present
        if text.startswith('```'):
            text = text.split('```')[1]
            if text.startswith('json'):
                text = text[4:]
        
        script = json.loads(text.strip())
        
        # Validate
        if 'scenes' not in script or len(script['scenes']) == 0:
            raise Exception("Invalid script: no scenes")
        
        return script
    
    def create_images(self, video_id: str, script: dict) -> list:
        """Create simple colored images with text"""
        
        image_files = []
        colors = [
            '#FF6B6B',  # Red
            '#4ECDC4',  # Teal
            '#45B7D1',  # Blue
            '#FFA07A',  # Orange
            '#98D8C8',  # Green
        ]
        
        for idx, scene in enumerate(script['scenes']):
            # Create image (1080x1920 for vertical video)
            img = Image.new('RGB', (1080, 1920), colors[idx % len(colors)])
            draw = ImageDraw.Draw(img)
            
            # Add scene number
            try:
                font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 80)
            except:
                font = ImageFont.load_default()
            
            text = f"Scene {idx + 1}"
            
            # Center text
            bbox = draw.textbbox((0, 0), text, font=font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]
            
            x = (1080 - text_width) // 2
            y = (1920 - text_height) // 2
            
            # Draw text with shadow
            draw.text((x+5, y+5), text, fill='black', font=font)
            draw.text((x, y), text, fill='white', font=font)
            
            # Save image
            img_path = self.output_dir / f'{video_id}_scene_{idx}.png'
            img.save(img_path)
            image_files.append(str(img_path))
        
        return image_files
    
    def generate_audio(self, video_id: str, script: dict) -> list:
        """Generate audio using Google TTS"""
        
        audio_files = []
        
        # Try Google Cloud TTS first
        try:
            client = texttospeech.TextToSpeechClient()
            
            for idx, scene in enumerate(script['scenes']):
                synthesis_input = texttospeech.SynthesisInput(text=scene['text'])
                voice = texttospeech.VoiceSelectionParams(
                    language_code='en-US',
                    name='en-US-Neural2-F',
                    ssml_gender=texttospeech.SsmlVoiceGender.FEMALE
                )
                audio_config = texttospeech.AudioConfig(
                    audio_encoding=texttospeech.AudioEncoding.MP3
                )
                
                response = client.synthesize_speech(
                    input=synthesis_input,
                    voice=voice,
                    audio_config=audio_config
                )
                
                audio_path = self.output_dir / f'{video_id}_audio_{idx}.mp3'
                with open(audio_path, 'wb') as out:
                    out.write(response.audio_content)
                
                audio_files.append(str(audio_path))
            
            return audio_files
            
        except Exception as e:
            print(f"   ⚠️  Google TTS failed: {e}")
            print("   🔄 Trying gTTS fallback...")
            
            # Fallback to gTTS (free, no auth needed)
            from gtts import gTTS
            
            for idx, scene in enumerate(script['scenes']):
                tts = gTTS(text=scene['text'], lang='en', slow=False)
                audio_path = self.output_dir / f'{video_id}_audio_{idx}.mp3'
                tts.save(str(audio_path))
                audio_files.append(str(audio_path))
            
            return audio_files
    
    def assemble_video(self, video_id: str, script: dict, image_files: list, audio_files: list) -> str:
        """Assemble final video using MoviePy"""
        
        clips = []
        
        for idx, (img_path, audio_path) in enumerate(zip(image_files, audio_files)):
            # Load audio to get duration
            audio_clip = AudioFileClip(audio_path)
            duration = audio_clip.duration
            
            # Create image clip with same duration
            img_clip = ImageClip(img_path, duration=duration)
            img_clip = img_clip.set_audio(audio_clip)
            
            clips.append(img_clip)
        
        # Concatenate all clips
        final_clip = concatenate_videoclips(clips, method="compose")
        
        # Export video
        video_path = self.output_dir / f'{video_id}_final.mp4'
        final_clip.write_videofile(
            str(video_path),
            codec='libx264',
            audio_codec='aac',
            fps=24,
            preset='medium',
            threads=4
        )
        
        # Cleanup
        final_clip.close()
        for clip in clips:
            clip.close()
        
        return str(video_path)
    
    def send_telegram(self, video_path: str, script: dict):
        """Send video to Telegram"""
        
        if not self.bot:
            return
        
        try:
            caption = f"🎬 {script['title']}\n\n{script.get('description', '')}"
            
            with open(video_path, 'rb') as video_file:
                self.bot.send_video(
                    chat_id=self.telegram_chat,
                    video=video_file,
                    caption=caption,
                    supports_streaming=True,
                    timeout=120
                )
        except TelegramError as e:
            print(f"   ⚠️  Telegram error: {e}")


def main():
    """Main entry point"""
    
    print("=" * 60)
    print("🎬 YouTube Kids Video Creator - MINIMAL VERSION")
    print("=" * 60)
    
    creator = VideoCreator()
    
    # Get topic from command line or use random
    topic = sys.argv[1] if len(sys.argv) > 1 else None
    
    # Create video!
    video_path = creator.create_video(topic)
    
    print("=" * 60)
    print(f"✅ SUCCESS! Video: {video_path}")
    print("=" * 60)


if __name__ == '__main__':
    main()
