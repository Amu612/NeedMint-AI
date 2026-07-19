import logging
import re
from typing import Any

class SecretFilter(logging.Filter):
    """Filters or redacts secrets like api keys, tokens, and passwords from logs."""
    
    # Match key-value patterns for secrets in dict-like strings or query parameters
    SECRETS_PATTERN = re.compile(
        r'(api[-_]?key|password|secret|token|auth|credential|jwt)\b.*?[\'"]?([a-zA-Z0-9_\-\.\:\~]{8,})[\'"]?',
        re.IGNORECASE
    )

    def filter(self, record: logging.LogRecord) -> bool:
        if not isinstance(record.msg, str):
            record.msg = str(record.msg)
        
        # Scrub secret patterns from message text
        record.msg = self.SECRETS_PATTERN.sub(r'\1= [REDACTED]', record.msg)
        
        if record.args:
            # Also scrub args if they contain string info
            new_args = []
            for arg in record.args:
                if isinstance(arg, str):
                    new_args.append(self.SECRETS_PATTERN.sub(r'\1= [REDACTED]', arg))
                else:
                    new_args.append(arg)
            record.args = tuple(new_args)
            
        return True


def setup_logging(level: str = "info") -> logging.Logger:
    log_level = getattr(logging, level.upper(), logging.INFO)
    
    logger = logging.getLogger("needmint")
    logger.setLevel(log_level)
    
    # Remove existing handlers
    if logger.handlers:
        for handler in logger.handlers[:]:
            logger.removeHandler(handler)
            
    handler = logging.StreamHandler()
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(message)s'
    )
    handler.setFormatter(formatter)
    handler.addFilter(SecretFilter())
    
    logger.addHandler(handler)
    logger.propagate = False
    
    return logger
