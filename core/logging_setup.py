"""
Logging configuration with log rotation and secret masking
"""
import logging
import logging.handlers
import re
from pathlib import Path


# Patterns to mask secrets in logs
SECRET_PATTERNS = [
    (r'(api[_-]?key["\s:=]+)([a-zA-Z0-9_-]{20,})', r'\1***MASKED***'),
    (r'(token["\s:=]+)([a-zA-Z0-9_-]{20,})', r'\1***MASKED***'),
    (r'(password["\s:=]+)([^\s"\']+)', r'\1***MASKED***'),
    (r'(secret["\s:=]+)([a-zA-Z0-9_-]{20,})', r'\1***MASKED***'),
]


class SecretMaskingFormatter(logging.Formatter):
    """Formatter that masks secrets in log messages"""
    
    def format(self, record):
        original = super().format(record)
        masked = original
        
        for pattern, replacement in SECRET_PATTERNS:
            masked = re.sub(pattern, replacement, masked, flags=re.IGNORECASE)
        
        return masked


def setup_logging(log_dir: str = "logs", level=logging.INFO):
    """
    Setup logging with rotation and secret masking.
    
    Args:
        log_dir: Directory for log files
        level: Logging level
    """
    log_path = Path(log_dir)
    log_path.mkdir(parents=True, exist_ok=True)
    
    # Create logger
    logger = logging.getLogger()
    logger.setLevel(level)
    
    # Clear existing handlers
    logger.handlers.clear()
    
    # Console handler (with colors if available)
    console_handler = logging.StreamHandler()
    console_handler.setLevel(level)
    console_formatter = SecretMaskingFormatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)
    
    # File handler with rotation (max 10MB per file, keep 10 files)
    file_handler = logging.handlers.RotatingFileHandler(
        log_path / 'agent.log',
        maxBytes=10 * 1024 * 1024,  # 10MB
        backupCount=10
    )
    file_handler.setLevel(logging.DEBUG)  # Keep more details in file
    file_formatter = SecretMaskingFormatter(
        '%(asctime)s - %(name)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    file_handler.setFormatter(file_formatter)
    logger.addHandler(file_handler)
    
    # Error file handler (errors only)
    error_handler = logging.handlers.RotatingFileHandler(
        log_path / 'errors.log',
        maxBytes=10 * 1024 * 1024,
        backupCount=5
    )
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(file_formatter)
    logger.addHandler(error_handler)
    
    return logger
