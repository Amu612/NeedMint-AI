import pandas as pd
from app.services.signal_extraction_service import signal_extraction_service


def test_deterministic_signal_extraction():
    df = pd.DataFrame({
        "row_id": ["row_000001", "row_000002"],
        "feedback_text": [
            "I wish there was a short term appliance rental app, because I am moving for 3 months.",
            "Frustrated with the slow delivery speed! It takes forever to get answers manually."
        ],
        "city": ["Pune", "Mumbai"]
    })
    
    signals = signal_extraction_service.extract_signals("mock_job", df, "feedback_text", "city")
    
    assert len(signals) == 2
    
    sig1 = signals[0]
    assert sig1.pain_type == "unmet_need"
    assert sig1.location == "Pune"
    assert sig1.urgency_score >= 0.3
    
    sig2 = signals[1]
    assert sig2.pain_type == "time_pain"
    assert sig2.location == "Mumbai"
    assert sig2.urgency_score > 0.5
