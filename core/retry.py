"""
Retry and backoff utilities for resilient API calls
"""
import time
import random
from typing import Callable, Any, Optional, Type, Tuple
from functools import wraps


class RetryConfig:
    """Configuration for retry behavior"""
    def __init__(
        self,
        max_attempts: int = 5,
        initial_delay: float = 1.0,
        max_delay: float = 60.0,
        exponential_base: float = 2.0,
        jitter: float = 0.1
    ):
        self.max_attempts = max_attempts
        self.initial_delay = initial_delay
        self.max_delay = max_delay
        self.exponential_base = exponential_base
        self.jitter = jitter


def calculate_delay(attempt: int, config: RetryConfig) -> float:
    """Calculate delay with exponential backoff and jitter"""
    delay = min(
        config.initial_delay * (config.exponential_base ** attempt),
        config.max_delay
    )
    
    # Add jitter
    jitter_amount = delay * config.jitter * (2 * random.random() - 1)
    return max(0, delay + jitter_amount)


def retry_with_backoff(
    config: Optional[RetryConfig] = None,
    exceptions: Tuple[Type[Exception], ...] = (Exception,),
    on_retry: Optional[Callable[[Exception, int], None]] = None
):
    """
    Decorator to retry a function with exponential backoff.
    
    Args:
        config: Retry configuration
        exceptions: Tuple of exceptions to catch and retry
        on_retry: Callback function called on each retry with (exception, attempt)
    """
    if config is None:
        config = RetryConfig()
    
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            last_exception = None
            
            for attempt in range(config.max_attempts):
                try:
                    return func(*args, **kwargs)
                
                except exceptions as e:
                    last_exception = e
                    
                    if attempt < config.max_attempts - 1:
                        delay = calculate_delay(attempt, config)
                        
                        if on_retry:
                            on_retry(e, attempt + 1)
                        
                        time.sleep(delay)
                    else:
                        # Last attempt failed
                        break
            
            # All attempts exhausted
            raise last_exception
        
        return wrapper
    return decorator


class RateLimiter:
    """Simple rate limiter for API calls"""
    
    def __init__(self, calls_per_minute: int):
        self.calls_per_minute = calls_per_minute
        self.min_interval = 60.0 / calls_per_minute
        self.last_call_time = 0.0
    
    def wait_if_needed(self):
        """Wait if necessary to respect rate limit"""
        now = time.time()
        time_since_last_call = now - self.last_call_time
        
        if time_since_last_call < self.min_interval:
            sleep_time = self.min_interval - time_since_last_call
            time.sleep(sleep_time)
        
        self.last_call_time = time.time()


def is_retryable_error(exception: Exception) -> bool:
    """
    Determine if an error is retryable.
    
    Retryable errors:
    - Network errors (timeout, connection)
    - 5xx server errors
    - 429 rate limit errors
    
    Non-retryable errors:
    - 4xx client errors (except 429)
    - Authentication errors
    - Validation errors
    """
    error_message = str(exception).lower()
    
    # Retryable conditions
    retryable_keywords = [
        'timeout',
        'connection',
        '5',  # 5xx errors
        '429',  # rate limit
        'quota',
        'unavailable',
        'deadline'
    ]
    
    # Non-retryable conditions
    non_retryable_keywords = [
        'invalid',
        'unauthorized',
        '401',
        '403',
        '404',
        'not found',
        'authentication',
        'permission'
    ]
    
    # Check non-retryable first
    if any(keyword in error_message for keyword in non_retryable_keywords):
        return False
    
    # Check retryable
    if any(keyword in error_message for keyword in retryable_keywords):
        return True
    
    # Default: retry on unknown errors (conservative approach)
    return True
