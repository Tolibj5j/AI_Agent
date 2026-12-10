"""
Topic Agent: Selects topics based on analytics and exploration/exploitation strategy
"""
import json
import random
from typing import Dict, List, Optional
from pathlib import Path
import google.generativeai as genai

from core import retry_with_backoff, RetryConfig


class TopicAgent:
    """
    Responsible for selecting video topics.
    Uses explore/exploit strategy: 80% proven topics, 20% new experiments.
    """
    
    def __init__(self, db, config: dict, budget_guard):
        self.db = db
        self.config = config
        self.budget_guard = budget_guard
        
        # Load seed topics and banned terms
        self.seed_topics = self._load_json('seed_topics.json')
        self.banned_terms = self._load_json('banned_terms.json')
        
        # Initialize Gemini
        genai.configure(api_key=self.config['gemini_api_key'])
        self.model = genai.GenerativeModel(self.config['models']['text']['primary'])
    
    def _load_json(self, filename: str) -> dict:
        """Load JSON configuration file"""
        path = Path(__file__).parent.parent / filename
        with open(path, 'r') as f:
            return json.load(f)
    
    @retry_with_backoff(RetryConfig(max_attempts=3))
    def select_topic(self, format: str) -> Dict:
        """
        Select a topic for video production.
        
        Args:
            format: 'short' or 'long'
        
        Returns:
            Dict with topic, theme, moral, hook
        """
        
        # Check budget
        can_proceed, reason = self.budget_guard.can_proceed(estimated_cost=0.001)
        if not can_proceed:
            raise Exception(f"Budget limit reached: {reason}")
        
        # Decide: explore or exploit?
        explore_ratio = self.config['topic_selection']['explore_ratio']
        is_exploring = random.random() < explore_ratio
        
        if is_exploring:
            # Explore: Try new topics
            topic_data = self._generate_new_topic(format)
        else:
            # Exploit: Use proven topics
            topic_data = self._select_proven_topic(format)
        
        # Check for similarity with recent videos (deduplication)
        if self._is_too_similar(topic_data):
            self.db.log_event('INFO', 'topic_agent', 'Topic too similar, regenerating')
            # Retry with opposite strategy
            if is_exploring:
                topic_data = self._select_proven_topic(format)
            else:
                topic_data = self._generate_new_topic(format)
        
        # Final safety check
        if self._contains_banned_content(topic_data):
            raise Exception("Topic contains banned content")
        
        self.db.log_event('INFO', 'topic_agent', f"Selected topic: {topic_data['theme']} ({format})")
        
        return topic_data
    
    def _generate_new_topic(self, format: str) -> Dict:
        """Generate a new creative topic using Gemini"""
        
        # Get recent themes to avoid
        recent_themes = self._get_recent_themes(days=60)
        
        prompt = f"""
        Generate a creative, engaging topic for a {format} children's story video.
        
        Requirements:
        - Target audience: children ages 5-10
        - Must have a clear moral lesson
        - Should be original and unique
        - No violence, scary content, or mature themes
        - No real people, copyrighted characters, or brand names
        
        Recently used themes to avoid:
        {', '.join(recent_themes)}
        
        Provide:
        1. Theme (one word or short phrase, e.g., "friendship", "honesty")
        2. Topic (brief description)
        3. Moral/lesson
        4. Hook (compelling opening line to grab attention in first 3 seconds)
        
        Respond in JSON format:
        {{
            "theme": "...",
            "topic": "...",
            "moral": "...",
            "hook": "..."
        }}
        """
        
        response = self.model.generate_content(prompt)
        
        # Parse JSON from response
        text = response.text.strip()
        if text.startswith('```json'):
            text = text[7:-3]
        elif text.startswith('```'):
            text = text[3:-3]
        
        topic_data = json.loads(text)
        topic_data['format'] = format
        
        # Track cost
        self.budget_guard.track_cost(
            'gemini_text',
            response.usage_metadata.prompt_token_count + response.usage_metadata.candidates_token_count,
            0.0001  # Approximate
        )
        
        return topic_data
    
    def _select_proven_topic(self, format: str) -> Dict:
        """Select from proven topics based on past performance"""
        
        # Get topic scores from database
        conn = self.db.connect()
        rows = conn.execute('''
            SELECT theme, score, samples
            FROM topic_scores
            WHERE format = ?
            AND samples >= 2
            ORDER BY score DESC
            LIMIT 10
        ''', (format,)).fetchall()
        
        if not rows:
            # No data yet, use seed topics
            return self._select_seed_topic(format)
        
        # Weighted random selection based on scores
        themes = [row['theme'] for row in rows]
        weights = [row['score'] for row in rows]
        
        selected_theme = random.choices(themes, weights=weights)[0]
        
        # Generate specific topic for this theme
        seed_topic = next(
            (t for t in self.seed_topics['topics'] if t['theme'] == selected_theme),
            None
        )
        
        if seed_topic:
            return {
                'theme': seed_topic['theme'],
                'topic': f"A story about {seed_topic['theme']}",
                'moral': f"Teaching the value of {seed_topic['theme']}",
                'hook': seed_topic['hook'],
                'format': format
            }
        else:
            # Generate new variation
            return self._generate_new_topic(format)
    
    def _select_seed_topic(self, format: str) -> Dict:
        """Select a random seed topic (cold start)"""
        seed = random.choice(self.seed_topics['topics'])
        return {
            'theme': seed['theme'],
            'topic': f"A story about {seed['theme']}",
            'moral': f"Teaching the value of {seed['theme']}",
            'hook': seed['hook'],
            'format': format
        }
    
    def _get_recent_themes(self, days: int = 60) -> List[str]:
        """Get themes used in the last N days"""
        conn = self.db.connect()
        rows = conn.execute('''
            SELECT DISTINCT theme
            FROM videos
            WHERE DATE(created_at) >= DATE('now', '-' || ? || ' days')
            AND theme IS NOT NULL
        ''', (days,)).fetchall()
        
        return [row['theme'] for row in rows]
    
    def _is_too_similar(self, topic_data: Dict) -> bool:
        """Check if topic is too similar to recent videos"""
        
        threshold = self.config['topic_selection']['similarity_threshold']
        window_days = self.config['topic_selection']['recency_window_days']
        
        recent_topics = self._get_recent_themes(window_days)
        
        # Simple keyword-based similarity (can be improved with embeddings)
        theme = topic_data['theme'].lower()
        topic = topic_data['topic'].lower()
        
        for recent in recent_topics:
            if theme == recent.lower():
                return True
            
            # Check keyword overlap
            theme_words = set(theme.split())
            recent_words = set(recent.lower().split())
            overlap = len(theme_words & recent_words)
            
            if overlap > 0 and len(theme_words) > 0:
                similarity = overlap / len(theme_words)
                if similarity > threshold:
                    return True
        
        return False
    
    def _contains_banned_content(self, topic_data: Dict) -> bool:
        """Check if topic contains banned terms"""
        
        text_to_check = ' '.join([
            topic_data.get('theme', ''),
            topic_data.get('topic', ''),
            topic_data.get('moral', ''),
            topic_data.get('hook', '')
        ]).lower()
        
        # Check all banned categories
        for category in ['banned_words', 'copyrighted_characters', 'brands', 'real_people']:
            for term in self.banned_terms.get(category, []):
                if term.lower() in text_to_check:
                    self.db.log_event(
                        'WARNING',
                        'topic_agent',
                        f"Banned term detected: {term}"
                    )
                    return True
        
        return False
