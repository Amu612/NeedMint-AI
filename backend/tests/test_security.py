import pytest
from pathlib import Path
from app.core.exceptions import SecurityError
from app.core.security import (
    sanitize_filename,
    validate_file_extension,
    validate_file_size,
    validate_mime_type,
    prevent_path_traversal
)


def test_sanitize_filename():
    assert sanitize_filename("test.csv") == "test.csv"
    assert sanitize_filename("nested/dir/test.csv") == "test.csv"
    assert sanitize_filename("../../etc/passwd.csv") == "passwd.csv"
    assert sanitize_filename("a#b$c.csv") == "a_b_c.csv"
    
    with pytest.raises(SecurityError):
        sanitize_filename("")


def test_validate_file_extension():
    assert validate_file_extension("test.csv") is True
    assert validate_file_extension("test.CSV") is True
    assert validate_file_extension("test.txt") is False
    assert validate_file_extension("test.csv.exe") is False


def test_validate_file_size():
    assert validate_file_size(1000, 2000) is True
    assert validate_file_size(3000, 2000) is False


def test_validate_mime_type():
    assert validate_mime_type("text/csv") is True
    assert validate_mime_type("application/vnd.ms-excel") is True
    assert validate_mime_type("text/html") is False


def test_prevent_path_traversal():
    parent = Path("/safe/parent/dir")
    safe_path = Path("/safe/parent/dir/uploads/file.csv")
    unsafe_path = Path("/safe/parent/dir/../../etc/file.csv")
    
    # Under Windows or Unix, test resolving paths using relative components:
    # We can mock this or use temporary directories to test resolution
    temp_parent = Path("C:/Temp/safe") if Path("C:/").exists() else Path("/tmp/safe")
    temp_parent.mkdir(parents=True, exist_ok=True)
    
    temp_safe = temp_parent / "file.csv"
    temp_safe.touch()
    
    # Should resolve fine
    prevent_path_traversal(temp_safe, temp_parent)
    
    temp_unsafe = temp_parent / "../unsafe_file.csv"
    with pytest.raises(SecurityError):
        prevent_path_traversal(temp_unsafe, temp_parent)
        
    # Cleanup
    if temp_safe.exists():
        temp_safe.unlink()
    try:
        temp_parent.rmdir()
    except Exception:
        pass
