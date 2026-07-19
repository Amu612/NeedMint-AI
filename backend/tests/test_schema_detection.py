import pandas as pd
from app.services.schema_detection_service import schema_detection_service


def test_schema_detection():
    df = pd.DataFrame({
        "id": [1, 2, 3],
        "user_email": ["alice@test.com", "bob@test.com", "charlie@test.com"],
        "complaint_description": [
            "The app crashes whenever I try to upload my profile pictures.",
            "I want a way to schedule freelancers for my bridal makeup sessions.",
            "It would be awesome if there was a short-term appliance rental service."
        ],
        "date_added": ["2024-01-01", "2024-02-01", "2024-03-01"],
        "satisfaction_rating": [1, 2, 4],
        "city_location": ["Mumbai", "Delhi", "Bangalore"],
        "channel_source": ["mobile_app", "web_app", "web_app"]
    })
    
    detection = schema_detection_service.detect_schema(df)
    
    assert detection.detected_mapping.text_column == "complaint_description"
    assert detection.detected_mapping.timestamp_column == "date_added"
    assert detection.detected_mapping.rating_column == "satisfaction_rating"
    assert detection.detected_mapping.location_column == "city_location"
    assert detection.detected_mapping.source_column == "channel_source"
    assert detection.detected_mapping.user_id_column == "user_email"
    assert detection.row_count == 3
