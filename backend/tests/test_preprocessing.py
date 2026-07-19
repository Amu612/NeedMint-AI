import pandas as pd
from app.utils.text_utils import clean_text, meets_min_length
from app.services.preprocessing_service import preprocessing_service


def test_clean_text():
    raw_html = "<p>Hello <b>World</b>!</p>"
    assert clean_text(raw_html) == "Hello World!"
    
    raw_url = "Check out https://google.com for info"
    assert clean_text(raw_url) == "Check out for info"
    
    raw_spacing = "  Too    many   spaces   \n\n  here "
    assert clean_text(raw_spacing) == "Too many spaces here"


def test_min_length():
    assert meets_min_length("short", 10) is False
    assert meets_min_length("sufficiently long text", 10) is True


def test_preprocessing_pipeline():
    # Mock storage_service save method for test run
    from app.services.file_storage_service import storage_service
    original_save = storage_service.save_job_artifact
    storage_service.save_job_artifact = lambda job_id, fname, data: None
    
    df = pd.DataFrame({
        "feedback": [
            "This is a long feedback about bugs in app.",
            None,
            "Short",
            "This is a long feedback about bugs in app.",
            "This is a long feedback about bugs in app.",
            "Another long feedback text representing complaints."
        ]
    })
    
    cleaned = preprocessing_service.preprocess("mock_job", "feedback", df)
    
    # 1. Null removed
    # 2. Short (< 10) removed
    # 3. Duplicate removed
    # 4. Cleaned text column exists
    assert "cleaned_text" in cleaned.columns
    assert len(cleaned) == 2  # feedback[0] and feedback[5] should remain
    
    # Restore original save
    storage_service.save_job_artifact = original_save
