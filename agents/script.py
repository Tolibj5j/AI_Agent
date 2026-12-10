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
        
        CRITICAL REQUIREMENTS:
        - Target duration: {fmt_config['duration_min']}-{fmt_config['duration_max']} seconds
        - Word count: MUST BE BETWEEN {fmt_config['words_min']}-{fmt_config['words_max']} words (THIS IS MANDATORY!)
        - Scenes: {fmt_config['scenes_min']}-{fmt_config['scenes_max']} scenes
        - Language: Simple English for children ages 5-10
        - Strong opening using the hook in first scene
        - Clear moral lesson at the end
        - Each scene should have one clear visual and 15-20 words of narration
        
        IMPORTANT: The total word count across ALL scenes MUST be {fmt_config['words_min']}-{fmt_config['words_max']} words.
        Make sure each scene has enough narration (15-20 words per scene).
        
        Provide ONLY valid JSON without any markdown formatting or extra text:
        {{
            "title": "catchy title under 100 characters",
            "description": "YouTube description with moral lesson",
            "tags": ["tag1", "tag2", "tag3"],
            "scenes": [
                {{
                    "narration": "15-20 words of narration for this scene...",
                    "image_prompt": "descriptive image prompt, child-friendly, colorful, storybook style, no text",
                    "duration_hint": 7.0
                }}
            ],
            "thumbnail_prompt": "compelling thumbnail image description"
        }}
        """
        
        response = self.model.generate_content(prompt)
        
        # Parse and validate JSON
        text = response.text.strip()
        
        # Clean up the text
        if '```json' in text:
            text = text.split('```json')[1].split('```')[0].strip()
        elif '```' in text:
            text = text.split('```')[1].split('```')[0].strip()
        
        # Remove any control characters
        import re
        text = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', text)
        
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
