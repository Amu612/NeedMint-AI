from app.models.schemas import ClusterResult
from app.services.scoring_service import scoring_service


def test_opportunity_scoring():
    # Setup mock cluster
    cluster = ClusterResult(
        cluster_id=1,
        label="Test Cluster",
        keywords=["appliance", "rent", "furniture"],
        size=10,
        coherence_score=0.9,
        representative_texts=["Rent appliances easily", "Need appliance rental"],
        signal_ids=["sig_1", "sig_2", "sig_3"]
    )
    
    # Setup mock signals
    signals = [
        {
            "signal_id": "sig_1",
            "urgency_score": 0.8,
            "willingness_to_pay_signal": 0.9,
            "pain_type": "unmet_need",
            "solution_mentioned": False,
            "location": "Mumbai"
        },
        {
            "signal_id": "sig_2",
            "urgency_score": 0.6,
            "willingness_to_pay_signal": 0.7,
            "pain_type": "frustration",
            "solution_mentioned": False,
            "location": "Mumbai"
        },
        {
            "signal_id": "sig_3",
            "urgency_score": 0.4,
            "willingness_to_pay_signal": 0.5,
            "pain_type": "workaround",
            "solution_mentioned": True, # Contradiction signal (existing alternative)
            "location": "Pune"
        }
    ]
    
    trends = {
        "available": True,
        "trends": {
            "1": {
                "slope": 0.25,
                "direction": "growing",
                "data_points": 5
            }
        }
    }
    
    anomalies = [
        {"signal_id": "sig_1", "anomaly_score": 0.2}
    ]
    
    opportunities = scoring_service.score_opportunities(
        [cluster], signals, trends, anomalies, total_signals=20, location_column="city"
    )
    
    assert len(opportunities) == 1
    opp = opportunities[0]
    
    assert opp.score.total > 0.0
    assert opp.score.total <= 100.0
    assert opp.score.frequency > 0.0
    assert opp.score.urgency > 0.0
    assert opp.score.willingness_to_pay > 0.0
    assert opp.score.solution_gap < 10.0 # because 1 of 3 had solution mentioned
    assert "geographic_concentration" not in opp.score.missing_components
