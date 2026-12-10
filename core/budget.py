"""
Budget monitoring and cost control
"""
from typing import Optional
from datetime import datetime
import os


class BudgetGuard:
    """
    Monitors API costs and enforces budget limits.
    Prevents runaway costs from infinite retries or bugs.
    """
    
    def __init__(self, db, config: dict):
        self.db = db
        self.max_daily_cost = float(os.getenv('MAX_DAILY_COST', 5.0))
        self.max_monthly_cost = float(os.getenv('MAX_MONTHLY_COST', 100.0))
        self.max_cost_per_video = float(os.getenv('MAX_COST_PER_VIDEO', 2.0))
        self.max_attempts = int(os.getenv('MAX_ATTEMPTS', 3))
    
    def can_proceed(self, estimated_cost: float = 0.0) -> tuple[bool, Optional[str]]:
        """
        Check if we can proceed with an operation given its estimated cost.
        Returns (can_proceed, reason_if_not)
        """
        
        # Check daily limit
        daily_cost = self.db.get_daily_cost()
        if daily_cost + estimated_cost > self.max_daily_cost:
            return False, f'Daily budget exceeded: ${daily_cost:.2f} / ${self.max_daily_cost:.2f}'
        
        # Check monthly limit
        monthly_cost = self.db.get_monthly_cost()
        if monthly_cost + estimated_cost > self.max_monthly_cost:
            return False, f'Monthly budget exceeded: ${monthly_cost:.2f} / ${self.max_monthly_cost:.2f}'
        
        return True, None
    
    def track_cost(
        self,
        service: str,
        units: float,
        cost: float,
        video_id: Optional[int] = None
    ):
        """Record a cost in the database"""
        self.db.track_api_usage(service, units, cost, video_id)
        
        # Log warning if approaching limits
        daily_cost = self.db.get_daily_cost()
        monthly_cost = self.db.get_monthly_cost()
        
        if daily_cost > self.max_daily_cost * 0.8:
            self.db.log_event(
                'WARNING',
                'budget',
                f'Daily budget at {daily_cost/self.max_daily_cost*100:.1f}%'
            )
        
        if monthly_cost > self.max_monthly_cost * 0.8:
            self.db.log_event(
                'WARNING',
                'budget',
                f'Monthly budget at {monthly_cost/self.max_monthly_cost*100:.1f}%'
            )
    
    def check_video_cost(self, video_id: int) -> tuple[bool, float]:
        """
        Check if a video has exceeded its cost limit.
        Returns (within_budget, total_cost)
        """
        conn = self.db.connect()
        row = conn.execute('''
            SELECT SUM(cost_estimate) as total
            FROM api_usage
            WHERE video_id = ?
        ''', (video_id,)).fetchone()
        
        total_cost = row['total'] or 0.0
        within_budget = total_cost < self.max_cost_per_video
        
        return within_budget, total_cost
    
    def check_attempts(self, video_id: int) -> tuple[bool, int]:
        """
        Check if a video has exceeded max retry attempts.
        Returns (can_retry, attempt_count)
        """
        video = self.db.get_video(video_id)
        if not video:
            return False, 0
        
        attempts = video.get('attempts', 0)
        can_retry = attempts < self.max_attempts
        
        return can_retry, attempts
    
    def get_budget_status(self) -> dict:
        """Get current budget usage status"""
        daily_cost = self.db.get_daily_cost()
        monthly_cost = self.db.get_monthly_cost()
        
        return {
            'daily': {
                'used': daily_cost,
                'limit': self.max_daily_cost,
                'remaining': max(0, self.max_daily_cost - daily_cost),
                'percent': min(100, daily_cost / self.max_daily_cost * 100)
            },
            'monthly': {
                'used': monthly_cost,
                'limit': self.max_monthly_cost,
                'remaining': max(0, self.max_monthly_cost - monthly_cost),
                'percent': min(100, monthly_cost / self.max_monthly_cost * 100)
            }
        }


# Cost estimation functions (approximate)
def estimate_gemini_text_cost(input_tokens: int, output_tokens: int, model: str = "flash") -> float:
    """
    Estimate cost for Gemini text generation.
    Prices as of 2024 (check current prices before deployment):
    - Flash: $0.075 / 1M input, $0.30 / 1M output
    - Pro: $1.25 / 1M input, $5.00 / 1M output
    """
    if "flash" in model.lower():
        input_cost = input_tokens * 0.075 / 1_000_000
        output_cost = output_tokens * 0.30 / 1_000_000
    else:  # Pro
        input_cost = input_tokens * 1.25 / 1_000_000
        output_cost = output_tokens * 5.00 / 1_000_000
    
    return input_cost + output_cost


def estimate_gemini_image_cost(num_images: int) -> float:
    """
    Estimate cost for Gemini image generation.
    Approximate: $0.04 per image (check current pricing)
    """
    return num_images * 0.04


def estimate_gemini_tts_cost(text_length: int) -> float:
    """
    Estimate cost for Gemini TTS.
    Approximate: $16 per 1M characters (check current pricing)
    """
    return text_length * 16 / 1_000_000
