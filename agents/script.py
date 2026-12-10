"""
Script Agent: Generates video scripts with scenes, narration, and prompts
"""
import json
from typing import Dict
import google.generativeai as genai
from jsonschema import validate, ValidationError

from core import retry_with_backoff, RetryConfig


SCRIPT_SCHEMA = {
    "type": "object",
    "required": ["title", "description", "tags", "scenes", "thumbnail_prompt"],
    "properties": {
        "title": {"type": "string", "maxLength": 100},
        "description": {"type": "string", "maxLength": 5000},
        "tags": {"type": "array", "items": {"type": "string"}, "maxItems": 15},
        "scenes": {
            "type": "array",
            "minItems": 6,
            "items": {
                "type": "object",
                "required": ["narration", "image_prompt", "duration_hint"],
                "properties": {
                    "narration": {"type": "string"},
                    "image_prompt": {"type": "string"},
                    "duration_hint": {"type": "number", "minimum": 3}
                }
            }
        },
        "thumbnail_prompt": {"type": "string"}
    }
}


class ScriptAgent:
    """Generates structured scripts for videos"""
    
    def __init__(self, db, config: dict, budget_guard):
        self.db = db
        self.config = config
        self.budget_guard = budget_guard
        
        genai.configure(api_key=self.config['gemini_api_key'])
        self.model = genai.GenerativeModel(self.config['models']['text']['primary'])
    
    @retry_with_backoff(RetryConfig(max_attempts=3))
    def generate_script(self, topic_data: Dict, format: str) -> Dict:
        """Generate a complete script for the video"""
        
        # Get format requirements
        fmt_config = self.config['content'][format]
        
        prompt = f"""
        Create a {format} video script for children based on this topic:
        
        Theme: {topic_data['theme']}
        Topic: {topic_data['topic']}
        Moral: {topic_data['moral']}
        Hook: {topic_data['hook']}
        
        Requirements:
        - Target duration: {fmt_config['duration_min']}-{fmt_config['duration_max']} seconds
        - Word count: {fmt_config['words_min']}-{fmt_config['words_max']} words
        - Scenes: {fmt_config['scenes_min']}-{fmt_config['scenes_max']}
        - Language: Simple English for children ages 5-10
        - Strong opening using the hook
        - Clear moral lesson at the end
        - Each scene should have one clear visual
        
        Provide:
        1. Title (catchy, max 100 chars)
        2. Description (for YouTube, includes moral)
        3. Tags (relevant keywords)
        4. Scenes (array of objects with narration, image_prompt, duration_hint)
        5. Thumbnail prompt (compelling image for thumbnail)
        
        Image prompts should:
        - Be descriptive and specific
        - Mention "child-friendly, colorful, storybook style"
        - NOT include text or letters
        - Describe a single clear scene
        
        Respond in valid JSON format matching this structure:
        {{
            "title": "...",
            "description": "...",
            "tags": ["tag1", "tag2", ...],
            "scenes": [
                {{
                    "narration": "...",
                    "image_prompt": "...",
                    "duration_hint": 5.0
                }}
            ],
            "thumbnail_prompt": "..."
        }}
        """
        
        response = self.model.generate_content(prompt)
        
        # Parse and validate JSON
        text = response.text.strip()
        if '```json' in text:
            text = text.split('```json')[1].split('```')[0].strip()
        elif '```' in text:
            text = text.split('```')[1].split('```')[0].strip()
        
        script = json.loads(text)
        
        # Validate against schema
        validate(instance=script, schema=SCRIPT_SCHEMA)
        
        # Additional validation
        self._validate_script(script, fmt_config)
        
        # Track cost
        self.budget_guard.track_cost(
            'gemini_text',
            response.usage_metadata.prompt_token_count + response.usage_metadata.candidates_token_count,
            0.0003
        )
        
        self.db.log_event('INFO', 'script_agent', f"Generated script: {script['title']}")
        
        return script
    
    def _validate_script(self, script: Dict, fmt_config: dict):
        """Additional validation beyond JSON schema"""
        
        # Check word count
        total_words = sum(len(scene['narration'].split()) for scene in script['scenes'])
        if not (fmt_config['words_min'] <= total_words <= fmt_config['words_max']):
            raise ValidationError(
                f"Word count {total_words} outside range {fmt_config['words_min']}-{fmt_config['words_max']}"
            )
        
        # Check scene count
        scene_count = len(script['scenes'])
        if not (fmt_config['scenes_min'] <= scene_count <= fmt_config['scenes_max']):
            raise ValidationError(
                f"Scene count {scene_count} outside range {fmt_config['scenes_min']}-{fmt_config['scenes_max']}"
            )
        
        # Check for forbidden content
        full_text = ' '.join([
            script['title'],
            script['description'],
            ' '.join(script['tags']),
            ' '.join(s['narration'] for s in script['scenes'])
        ]).lower()
        
        # Simple checks
        forbidden_words = ['kill', 'die', 'blood', 'weapon', 'scary', 'horror']
        for word in forbidden_words:
            if word in full_text:
                raise ValidationError(f"Script contains forbidden word: {word}")
