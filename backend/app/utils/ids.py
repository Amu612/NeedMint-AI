import uuid
import datetime

def generate_job_id() -> str:
    now = datetime.datetime.now()
    hex_part = uuid.uuid4().hex[:8]
    return f"job_{now.strftime('%Y%m%d_%H%M%S')}_{hex_part}"

def generate_signal_id() -> str:
    return f"sig_{uuid.uuid4().hex[:12]}"

def generate_opportunity_id() -> str:
    return f"opp_{uuid.uuid4().hex[:12]}"
