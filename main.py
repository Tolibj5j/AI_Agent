#!/usr/bin/env python3
"""
YouTube Kids Video Creator - ULTRA SIMPLE VERSION
Bitta fayl - hammasi bu yerda!
"""
import os
from pathlib import Path
from datetime import datetime
import json

# APIs
import google.generativeai as genai
from gtts import gTTS

# Image/Video
from PIL import Image, ImageDraw, ImageFont
from moviepy.editor import ImageClip, AudioFileClip, concatenate_videoclips

# Telegram
from telegram import Bot


class SimpleVideoCreator:
    """Ultra simple video creator"""
    
    def __init__(self):
        # Keys
        self.gemini_key = os.getenv('GEMINI_API_KEY')
        if not self.gemini_key:
            raise Exception("❌ GEMINI_API_KEY not set!")
        
        # Setup
        genai.configure(api_key=self.gemini_key)
        self.model = genai.GenerativeModel('gemini-pro')
        
        # Telegram
        self.bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
        self.chat_id = os.getenv('TELEGRAM_CHAT_ID')
        self.bot = Bot(token=self.bot_token) if self.bot_token else None
        
        # Folders
        self.output = Path('output')
        self.output.mkdir(exist_ok=True)
        
        print("✅ VideoCreator ready!")
    
    def create_video(self, topic=None):
        """Create complete video - ONE function!"""
        
        video_id = datetime.now().strftime('%Y%m%d_%H%M%S')
        print(f"\n{'='*60}")
        print(f"🎬 Creating video: {video_id}")
        print(f"{'='*60}\n")
        
        # Step 1: Script
        print("📝 Step 1/5: Generating script...")
        script = self._generate_script(topic)
        print(f"   ✅ Title: {script['title']}")
        print(f"   ✅ Scenes: {len(script['scenes'])}")
        
        # Step 2: Images
        print("\n🎨 Step 2/5: Creating images...")
        images = self._create_images(video_id, script)
        print(f"   ✅ Created {len(images)} images")
        
        # Step 3: Audio
        print("\n🎙️ Step 3/5: Generating audio...")
        audios = self._create_audio(video_id, script)
        print(f"   ✅ Created {len(audios)} audio files")
        
        # Step 4: Video
        print("\n🎬 Step 4/5: Assembling video...")
        video_path = self._assemble_video(video_id, images, audios)
        print(f"   ✅ Video: {video_path}")
        
        # Step 5: Telegram
        print("\n📱 Step 5/5: Sending to Telegram...")
        if self.bot:
            self._send_telegram(video_path, script)
            print("   ✅ Sent to Telegram!")
        else:
            print("   ⚠️ Telegram not configured")
        
        print(f"\n{'='*60}")
        print(f"✅ SUCCESS! Video: {video_path}")
        print(f"{'='*60}\n")
        
        return video_path
    
    def _generate_script(self, topic):
        """Generate script with Gemini"""
        
        prompt = f"""
Create a kids story video script (30-40 seconds total).

Topic: {topic or "Random fun educational story"}

Output format (JSON only, no markdown):
{{
  "title": "Story Title",
  "description": "Brief description",
  "scenes": [
    {{"text": "Scene narration", "duration": 7}}
  ]
}}

Requirements:
- 3-4 scenes
- Each scene 7-10 seconds
- Simple English for kids
- Educational and fun
- Total: 30-40 seconds

Output ONLY JSON.
"""
        
        response = self.model.generate_content(prompt)
        text = response.text.strip()
        
        # Clean markdown
        if '```' in text:
            text = text.split('```')[1]
            if text.startswith('json'):
                text = text[4:]
            text = text.strip()
        
        return json.loads(text)
    
    def _create_images(self, video_id, script):
        """Create simple colored images"""
        
        images = []
        colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A', '#98D8C8']
        
        for i, scene in enumerate(script['scenes']):
            # Create image
            img = Image.new('RGB', (1080, 1920), colors[i % len(colors)])
            draw = ImageDraw.Draw(img)
            
            # Add text
            try:
                font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 100)
            except:
                font = ImageFont.load_default()
            
            text = f"Scene {i+1}"
            bbox = draw.textbbox((0, 0), text, font=font)
            x = (1080 - (bbox[2] - bbox[0])) // 2
            y = (1920 - (bbox[3] - bbox[1])) // 2
            
            # Shadow + text
            draw.text((x+5, y+5), text, fill='black', font=font)
            draw.text((x, y), text, fill='white', font=font)
            
            # Save
            path = self.output / f'{video_id}_img_{i}.png'
            img.save(path)
            images.append(str(path))
        
        return images
    
    def _create_audio(self, video_id, script):
        """Generate audio with gTTS"""
        
        audios = []
        
        for i, scene in enumerate(script['scenes']):
            tts = gTTS(text=scene['text'], lang='en', slow=False)
            path = self.output / f'{video_id}_audio_{i}.mp3'
            tts.save(str(path))
            audios.append(str(path))
        
        return audios
    
    def _assemble_video(self, video_id, images, audios):
        """Assemble with MoviePy"""
        
        clips = []
        
        for img_path, audio_path in zip(images, audios):
            audio = AudioFileClip(audio_path)
            clip = ImageClip(img_path, duration=audio.duration)
            clip = clip.set_audio(audio)
            clips.append(clip)
        
        # Concatenate
        final = concatenate_videoclips(clips, method="compose")
        
        # Export
        video_path = self.output / f'{video_id}.mp4'
        final.write_videofile(
            str(video_path),
            codec='libx264',
            audio_codec='aac',
            fps=24,
            preset='medium'
        )
        
        # Cleanup
        final.close()
        for clip in clips:
            clip.close()
        
        return str(video_path)
    
    def _send_telegram(self, video_path, script):
        """Send to Telegram"""
        
        if not self.bot:
            return
        
        caption = f"🎬 {script['title']}\n\n{script.get('description', '')}"
        
        with open(video_path, 'rb') as video:
            self.bot.send_video(
                chat_id=self.chat_id,
                video=video,
                caption=caption,
                supports_streaming=True,
                timeout=120
            )


def main():
    """Main entry point"""
    
    import sys
    
    creator = SimpleVideoCreator()
    topic = sys.argv[1] if len(sys.argv) > 1 else None
    creator.create_video(topic)


if __name__ == '__main__':
    main()
