"""End-to-end verification test for NeedMint AI pipeline."""
import requests
import time
import json
import sys

BASE = "http://localhost:8000/api"
DEMO_CSV = "data/demo/needmint_demo_data.csv"
TIMEOUT_SECONDS = 300  # 5 minute max wait


def step(name):
    print(f"\n{'='*60}")
    print(f"  STEP: {name}")
    print(f"{'='*60}")


def check(label, condition, detail=""):
    status = "PASS" if condition else "FAIL"
    print(f"  [{status}] {label}" + (f" — {detail}" if detail else ""))
    if not condition:
        return False
    return True


def main():
    all_passed = True

    # 1. Health check
    step("Health Check")
    r = requests.get(f"{BASE}/health")
    all_passed &= check("GET /api/health returns 200", r.status_code == 200)
    health = r.json()
    all_passed &= check("Status is healthy", health.get("status") == "healthy")
    all_passed &= check("Version present", "version" in health)
    print(f"  Info: demo_mode={health.get('demo_mode')}, watsonx={health.get('watsonx_available')}")

    # 2. Upload CSV
    step("Upload Demo CSV")
    with open(DEMO_CSV, "rb") as f:
        r = requests.post(f"{BASE}/upload", files={"file": ("demo.csv", f, "text/csv")})
    all_passed &= check("POST /api/upload returns 200", r.status_code == 200, f"status={r.status_code}")
    upload = r.json()
    job_id = upload.get("job_id", "")
    all_passed &= check("Job ID returned", bool(job_id), job_id)
    all_passed &= check("Schema detection returned", "schema_detection" in upload)
    
    schema = upload.get("schema_detection", {})
    detected = schema.get("detected_mapping", {})
    text_col = detected.get("text_column", "")
    all_passed &= check("Text column detected", bool(text_col), text_col)
    all_passed &= check("Row count > 0", schema.get("row_count", 0) > 0, f"rows={schema.get('row_count')}")
    print(f"  Detected columns: {json.dumps(detected, indent=2)}")

    # 3. Start Analysis
    step("Start Analysis Pipeline")
    analysis_body = {"text_column": text_col}
    
    # Add optional columns if detected
    for col_key in ["timestamp_column", "rating_column", "location_column", "category_column", "source_column"]:
        val = detected.get(col_key)
        if val:
            analysis_body[col_key] = val
    
    r = requests.post(f"{BASE}/analyze/{job_id}", json=analysis_body)
    all_passed &= check("POST /api/analyze returns 200", r.status_code == 200, f"status={r.status_code}")
    print(f"  Analysis response: {r.json()}")

    # 4. Poll for completion
    step("Polling Pipeline Progress")
    start_time = time.time()
    final_status = "unknown"
    last_stage = ""
    
    while time.time() - start_time < TIMEOUT_SECONDS:
        r = requests.get(f"{BASE}/jobs/{job_id}")
        if r.status_code != 200:
            print(f"  [WARN] Status poll returned {r.status_code}")
            time.sleep(3)
            continue
        
        status_data = r.json()
        current_status = status_data.get("status", "unknown")
        current_stage = status_data.get("current_stage", "")
        progress = status_data.get("progress_percent", 0)
        completed = status_data.get("stages_completed", [])
        
        if current_stage != last_stage:
            elapsed = round(time.time() - start_time, 1)
            print(f"  [{elapsed}s] Stage: {current_stage} | Progress: {progress}% | Completed: {len(completed)} stages")
            last_stage = current_stage
        
        if current_status in ("completed", "failed"):
            final_status = current_status
            break
        
        time.sleep(3)
    
    elapsed_total = round(time.time() - start_time, 1)
    all_passed &= check("Pipeline completed", final_status == "completed", f"status={final_status}, time={elapsed_total}s")
    
    if final_status == "failed":
        error = status_data.get("error", "unknown")
        print(f"  [ERROR] Pipeline failed: {error}")
        sys.exit(1)
    
    if final_status not in ("completed", "failed"):
        print(f"  [ERROR] Pipeline timed out after {TIMEOUT_SECONDS}s")
        sys.exit(1)

    # 5. Check Opportunities
    step("Verify Opportunities Endpoint")
    r = requests.get(f"{BASE}/opportunities/{job_id}")
    all_passed &= check("GET /api/opportunities returns 200", r.status_code == 200)
    opportunities = r.json()
    all_passed &= check("Opportunities is a list", isinstance(opportunities, list))
    all_passed &= check("At least 1 opportunity found", len(opportunities) > 0, f"count={len(opportunities)}")
    
    if opportunities:
        opp = opportunities[0]
        all_passed &= check("First opportunity has title", bool(opp.get("title")))
        all_passed &= check("First opportunity has score", "score" in opp)
        all_passed &= check("First opportunity has verdict", "verdict" in opp)
        all_passed &= check("First opportunity has keywords", isinstance(opp.get("keywords"), list))
        print(f"  Top opportunity: {opp.get('title', 'N/A')} (score={opp.get('score',{}).get('total',0)})")

    # 6. Check Report
    step("Verify Report Endpoint")
    r = requests.get(f"{BASE}/reports/{job_id}")
    all_passed &= check("GET /api/reports returns 200", r.status_code == 200)
    report = r.json()
    all_passed &= check("Report has job_id", report.get("job_id") == job_id)
    all_passed &= check("Report has summary", bool(report.get("summary")))
    all_passed &= check("Report has top_opportunities", isinstance(report.get("top_opportunities"), list))
    print(f"  Signals: {report.get('signals_extracted')}, Clusters: {report.get('clusters_found')}, Opportunities: {report.get('opportunities_found')}")

    # 7. Check RAG
    step("Verify RAG Endpoint")
    rag_body = {"job_id": job_id, "question": "What are the most common unmet needs?"}
    r = requests.post(f"{BASE}/rag/query", json=rag_body)
    all_passed &= check("POST /api/rag/query returns 200", r.status_code == 200, f"status={r.status_code}")
    rag = r.json()
    all_passed &= check("RAG answer is non-empty", bool(rag.get("answer")))
    all_passed &= check("RAG evidence is a list", isinstance(rag.get("evidence"), list))
    print(f"  RAG answer (first 200 chars): {rag.get('answer', '')[:200]}")

    # 8. Check Agents endpoint
    step("Verify Agents Endpoint")
    r = requests.get(f"{BASE}/agents/{job_id}")
    all_passed &= check("GET /api/agents returns 200", r.status_code == 200)
    agents = r.json()
    all_passed &= check("Agent verdicts returned", isinstance(agents, dict))
    if agents:
        first_opp_id = list(agents.keys())[0]
        first_verdicts = agents[first_opp_id]
        agent_names = list(first_verdicts.keys())
        all_passed &= check("Multiple agents ran", len(agent_names) >= 5, f"agents={agent_names}")
        all_passed &= check("Evidence judge present", "evidence_judge" in first_verdicts)

    # Summary
    print(f"\n{'='*60}")
    print(f"  SUMMARY")
    print(f"{'='*60}")
    print(f"  All checks passed: {all_passed}")
    print(f"  Total pipeline time: {elapsed_total}s")
    print(f"  Job ID: {job_id}")
    
    if all_passed:
        print(f"\n  ✅ END-TO-END VERIFICATION PASSED")
    else:
        print(f"\n  ❌ SOME CHECKS FAILED — review output above")
    
    sys.exit(0 if all_passed else 1)


if __name__ == "__main__":
    main()
