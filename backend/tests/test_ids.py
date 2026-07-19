import pytest
from app.utils.ids import generate_job_id, generate_signal_id, generate_opportunity_id


def test_ids_generation():
    job_id = generate_job_id()
    assert job_id.startswith("job_")
    assert len(job_id) > 15
    
    sig_id = generate_signal_id()
    assert sig_id.startswith("sig_")
    assert len(sig_id) > 10
    
    opp_id = generate_opportunity_id()
    assert opp_id.startswith("opp_")
    assert len(opp_id) > 10
    
    # Test uniqueness
    job_ids = {generate_job_id() for _ in range(100)}
    assert len(job_ids) == 100
