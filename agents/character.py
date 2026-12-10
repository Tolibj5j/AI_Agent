"""
Character Agent: Generates consistent character images for scenes
"""
import os
import base64
from pathlib import Path
from typing import Dict, List, Optional
import google.generativeai as genai
from PIL import Image
import io

from core import retry_with_backoff, RetryConfig


class CharacterAgent:
    """
    Responsible for generating consistent character images.
    Uses reference images and detailed character sheets for consistency.
    """
    
    def __init__(self, db, config: dict, budget_guard):
        self.db = db
        self.config = config
        self.budget_guard = budget_guard
        
        # Initialize Gemini
        genai.configure(api_key=config['gemini_api_key'])
        self.model = genai.GenerativeModel(config['models']['text']['primary'])
        
        # Create media directories
        self.media_dir = Path('media')
        self.images_dir = self.media_dir / 'images'
        self.images_dir.mkdir(parents=True, exist_ok=True)
    
    def get_or_create_character(self, character_name: str) -> Dict:
        """Get existing character or create new one"""
        
        conn = self.db.connect()
        char = conn.execute(
            'SELECT * FROM characters WHERE name = ?',
            (character_name,)
        ).fetchone()
        
        if char:
            return dict(char)
        
        # Create new character
        self.db.log_event('INFO', 'character_agent', f'Creating new character: {character_name}')
        
        # Generate character description
        sheet = self._generate_character_sheet(character_name)
        
        # Create reference image (placeholder for now - will use Stable Diffusion)
        reference_path = str(self.images_dir / f'char_{character_name.lower()}_ref.png')
        
        # Save to database
        conn.execute('''
            INSERT INTO characters (name, sheet, reference_image)
            VALUES (?, ?, ?)
        ''', (character_name, sheet, reference_path))
        conn.commit()
        
        return {
            'name': character_name,
            'sheet': sheet,
            'reference_image': reference_path
        }
    
    @retry_with_backoff(RetryConfig(max_attempts=3))
    def _generate_character_sheet(self, character_name: str) -> str:
        """Generate detailed character description for consistency"""
        
        prompt = f"""
        Create a detailed character description for a children's story character named {character_name}.
        
        Include:
        - Species/type (animal, human, creature)
        - Physical appearance (colors, features, clothing)
        - Age/size
        - Distinctive features
        - Personality traits
        
        Make it child-friendly, colorful, and suitable for storybook illustrations.
        Keep it under 200 words.
        Be very specific about visual details for consistency.
        """
        
        response = self.model.generate_content(prompt)
        
        # Track cost
        self.budget_guard.track_cost(
            'gemini_text',
            response.usage_metadata.prompt_token_count + response.usage_metadata.candidates_token_count,
            0.00005
        )
        
        return response.text.strip()
    
    @retry_with_backoff(RetryConfig(max_attempts=3))
    def generate_scene_image(
        self,
        video_id: int,
        scene_idx: int,
        image_prompt: str,
        characters: List[str] = None
    ) -> str:
        """
        Generate image for a scene.
        
        For now, creates placeholder. In full version:
        - Use Stable Diffusion locally
        - Or use image generation API
        """
        
        # Check budget
        can_proceed, reason = self.budget_guard.can_proceed(estimated_cost=0.03)
        if not can_proceed:
            raise Exception(f"Budget limit: {reason}")
        
        # Build full prompt with style and character references
        style_prompt = self.config['style_prompt']
        
        full_prompt = f"{image_prompt}\n\nStyle: {style_prompt}"
        
        # Add character descriptions if any
        if characters:
            for char_name in characters:
                char = self.get_or_create_character(char_name)
                full_prompt += f"\n\nCharacter {char_name}: {char['sheet']}"
        
        # Generate image (placeholder - will implement Stable Diffusion)
        image_path = self._generate_image_placeholder(video_id, scene_idx, full_prompt)
        
        self.db.log_event(
            'INFO',
            'character_agent',
            f'Generated image for video {video_id}, scene {scene_idx}'
        )
        
        return image_path
    
    def _generate_image_placeholder(
        self,
        video_id: int,
        scene_idx: int,
        prompt: str
    ) -> str:
        """
        Create placeholder image.
        TODO: Replace with Stable Diffusion local generation.
        """
        
        # Create a simple colored placeholder
        from PIL import Image, ImageDraw, ImageFont
        
        # Determine format from video
        video = self.db.get_video(video_id)
        format_config = self.config['content'][video['format']]
        
        # Parse resolution (e.g., "1080x1920")
        width, height = map(int, format_config['resolution'].split('x'))
        
        # Create image with gradient background
        img = Image.new('RGB', (width, height), color=(135, 206, 235))  # Sky blue
        draw = ImageDraw.Draw(img)
        
        # Add colored rectangle for variety
        colors = [(255, 182, 193), (173, 216, 230), (255, 218, 185), (221, 160, 221)]
        color = colors[scene_idx % len(colors)]
        draw.rectangle([(50, 50), (width-50, height-50)], fill=color)
        
        # Add text
        text = f"Scene {scene_idx + 1}"
        
        # Try to use a font, fallback to default
        try:
            font_large = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 80)
            font_small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 30)
        except:
            font_large = ImageFont.load_default()
            font_small = ImageFont.load_default()
        
        # Draw scene number
        bbox = draw.textbbox((0, 0), text, font=font_large)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        
        x = (width - text_width) // 2
        y = height // 3
        
        draw.text((x, y), text, fill=(50, 50, 50), font=font_large)
        
        # Draw prompt snippet
        prompt_text = prompt[:60] + "..." if len(prompt) > 60 else prompt
        bbox2 = draw.textbbox((0, 0), prompt_text, font=font_small)
        text_width2 = bbox2[2] - bbox2[0]
        x2 = (width - text_width2) // 2
        y2 = y + text_height + 50
        
        draw.text((x2, y2), prompt_text, fill=(80, 80, 80), font=font_small)
        
        # Save
        image_path = str(self.images_dir / f'video_{video_id}_scene_{scene_idx}.png')
        img.save(image_path)
        
        return image_path
    
    def generate_thumbnail(self, video_id: int, thumbnail_prompt: str) -> str:
        """Generate thumbnail image for video"""
        
        # Thumbnail is always 1280x720
        img = Image.new('RGB', (1280, 720), color=(255, 100, 100))  # Red background
        draw = ImageDraw.Draw(img)
        
        try:
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 60)
        except:
            font = ImageFont.load_default()
        
        text = f"THUMBNAIL\n{thumbnail_prompt[:50]}"
        draw.text((100, 300), text, fill=(255, 255, 255), font=font)
        
        thumbnail_path = str(self.images_dir / f'video_{video_id}_thumb.jpg')
        img.save(thumbnail_path, 'JPEG', quality=95)
        
        return thumbnail_path
