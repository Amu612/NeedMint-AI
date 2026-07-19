import os
import re
import uuid
import time
from pathlib import Path
from typing import List, Dict, Optional
from app.core.exceptions import SecurityError


SECURITY_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "X-XSS-Protection": "1; mode=block",
    "Strict-Transport-Security": "max-age=63072000; includeSubDomains; preload",
    "Content-Security-Policy": "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self' http://localhost:8000 http://localhost:5173 http://localhost:3000;",
    "Referrer-Policy": "strict-origin-when-cross-origin"
}


def sanitize_filename(filename: str) -> str:
    """Strip directories and keep only base name. Replace non-alphanumeric (except .-_) with underscores."""
    if not filename:
        raise SecurityError("Filename is empty or invalid")
        
    # Get base name to prevent directory traversal
    base_name = Path(filename).name
    
    # Split name and suffix
    stem = Path(base_name).stem
    suffix = Path(base_name).suffix
    
    # Sanitize stem
    sanitized_stem = re.sub(r'[^a-zA-Z0-9\-_]', '_', stem)
    # Sanitize suffix (usually just letters and dot)
    sanitized_suffix = re.sub(r'[^a-zA-Z0-9\.]', '', suffix)
    
    final_name = f"{sanitized_stem}{sanitized_suffix}"
    if not final_name or final_name.startswith('.'):
        raise SecurityError("Filename sanitization resulted in empty name")
        
    return final_name[:255]


def validate_file_extension(filename: str, allowed: Optional[List[str]] = None) -> bool:
    if allowed is None:
        allowed = [".csv"]
    suffix = Path(filename).suffix.lower()
    return suffix in allowed


def validate_file_size(size: int, max_bytes: int) -> bool:
    return size <= max_bytes


def validate_mime_type(content_type: str, allowed: Optional[List[str]] = None) -> bool:
    if allowed is None:
        allowed = ["text/csv", "application/vnd.ms-excel", "application/octet-stream", "text/plain"]
    return content_type.lower() in allowed


def prevent_path_traversal(filepath: Path, allowed_parent: Path) -> Path:
    """Resolve paths and ensure filepath starts with allowed_parent."""
    try:
        resolved_parent = allowed_parent.resolve()
        resolved_filepath = filepath.resolve()
    except Exception as e:
        raise SecurityError(f"Path resolution failed: {e}")
        
    if not str(resolved_filepath).startswith(str(resolved_parent)):
        raise SecurityError("Potential path traversal attack detected")
        
    return resolved_filepath


def generate_safe_filename(original: str, prefix: str = "") -> str:
    original_sanitized = sanitize_filename(original)
    suffix = Path(original_sanitized).suffix
    random_hex = uuid.uuid4().hex[:12]
    return f"{prefix}{random_hex}{suffix}"


class RateLimiter:
    """In-memory rate limiter using token bucket algorithm."""
    
    def __init__(self, max_calls: int = 60, period: int = 60):
        self.max_calls = max_calls
        self.period = period
        self.clients: Dict[str, List[float]] = {}

    def check(self, client_id: str) -> bool:
        now = time.time()
        
        # Initialize client if not present
        if client_id not in self.clients:
            self.clients[client_id] = []
            
        # Filter calls outside period window
        self.clients[client_id] = [t for t in self.clients[client_id] if now - t < self.period]
        
        if len(self.clients[client_id]) >= self.max_calls:
            return False
            
        self.clients[client_id].append(now)
        return True
