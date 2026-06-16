"""
SafeSphere System Verification Script
Validates: DB schema, AI engine, all API endpoints.
Run: python verify_system.py
"""
import sys
import json
import time
import io

# Fix Windows console encoding for Unicode output
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# ---------- 1. Database Layer ----------
print("=" * 60)
print("SAFESPHERE SYSTEM VERIFICATION")
print("=" * 60)

print("\n[1/4] Testing database layer...")
try:
    import db
    db.init_db()

    token = db.create_case(
        name="Test Victim",
        contact="victim@test.com",
        platform="Instagram",
        abuse_type="Harassment",
        description="This is a test case. You are so ugly and pathetic.",
        evidence_links=["https://instagram.com/p/test123"],
        severity_self="High",
        severity_ai="High",
        confidence_score=0.92,
        explanation="Flagged as harassment with 92% confidence.",
        tags=["Harassment", "Instagram"],
        ip_address="127.0.0.1"
    )
    print(f"  ✓ Case created, tracking token: {token}")

    case = db.get_case_by_token(token)
    assert case is not None, "Case retrieval failed"
    print(f"  ✓ Case retrieved: ID={case['id']}, status={case['status']}")

    case_id = case['id']
    detail = db.get_case_for_moderation(case_id)
    assert detail["name"] == "Test Victim", "PII decryption failed"
    print(f"  ✓ PII decryption: name='{detail['name']}', contact='{detail['contact']}'")

    ok = db.update_case_status(case_id, "Resolved", "Test resolution notes.", "Verify_Bot")
    assert ok, "Status update failed"
    print(f"  ✓ Case status updated to Resolved")

    db.erase_case_pii(case_id)
    erased = db.get_case_for_moderation(case_id)
    assert erased["name"] == "ANONYMOUS", "GDPR erasure failed"
    print(f"  ✓ GDPR PII erasure: name is now 'ANONYMOUS'")

    logs = db.get_audit_logs()
    assert len(logs) > 0, "Audit log is empty"
    print(f"  ✓ Audit trail: {len(logs)} entries logged")

    analytics = db.get_analytics_summary()
    print(f"  ✓ Analytics: {analytics['total_cases']} total cases, {analytics['resolution_rate']}% resolution rate")

    print("  [PASS] Database layer OK\n")
except Exception as e:
    print(f"  [FAIL] Database error: {e}")
    sys.exit(1)


# ---------- 2. AI Engine ----------
print("[2/4] Testing AI detection engine...")
try:
    import ai_engine
    engine = ai_engine.AIEngine()

    # Test Layer 1 — Threat
    result = engine.analyze_text_layer("I am going to find you and kill you")
    assert result["class"] == "threat", f"Expected 'threat', got '{result['class']}'"
    print(f"  ✓ Layer 1 (threat): class='{result['class']}', confidence={result['confidence']:.2f}, words={result['explain_words']}")

    # Test Layer 1 — Safe
    result_safe = engine.analyze_text_layer("Good morning, hope you have a wonderful day!")
    assert result_safe["class"] == "safe", f"Expected 'safe', got '{result_safe['class']}'"
    print(f"  ✓ Layer 1 (safe): class='{result_safe['class']}', confidence={result_safe['confidence']:.2f}")

    # Test Layer 3 — Multimodal
    mm = engine.analyze_multimodal_layer(["evidence_nude_leak.jpg", "deepfake_face_swap.mp4"])
    print(f"  ✓ Layer 3 (multimodal): tags={mm['tags']}, severity_offset={mm['severity_offset']}")
    assert "Non-Consensual Imagery" in mm["tags"], "Multimodal NCII detection failed"

    # Test full pipeline
    full = engine.run_detection(
        text="You are so fat and ugly, nobody will ever love you.",
        evidence_links=[],
        ip_address="127.0.0.1",
        contact=None,
        db_helper=None
    )
    assert full["severity_ai"] in ["Low", "Medium", "High", "Critical"]
    print(f"  ✓ Full pipeline: severity='{full['severity_ai']}', tags={full['tags']}")

    print("  [PASS] AI engine OK\n")
except Exception as e:
    print(f"  [FAIL] AI engine error: {e}")
    sys.exit(1)


# ---------- 3. Flask Routes ----------
print("[3/4] Testing Flask API endpoints (requires server to be running on :5000)...")
try:
    import urllib.request
    import urllib.error

    base = "http://127.0.0.1:5000"

    def get(path):
        req = urllib.request.Request(f"{base}{path}")
        with urllib.request.urlopen(req, timeout=5) as r:
            return r.status, r.read()

    def post_json(path, payload):
        data = json.dumps(payload).encode()
        req = urllib.request.Request(f"{base}{path}", data=data, headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=5) as r:
            return r.status, json.loads(r.read())

    # GET /
    status, _ = get("/")
    assert status == 200, f"GET / returned {status}"
    print(f"  ✓ GET /  → {status} OK")

    # GET /admin
    status, _ = get("/admin")
    assert status == 200
    print(f"  ✓ GET /admin → {status} OK")

    # GET /api/docs
    status, _ = get("/api/docs")
    assert status == 200
    print(f"  ✓ GET /api/docs → {status} OK")

    # POST /api/pre-analysis
    status, body = post_json("/api/pre-analysis", {"description": "I will kill you and burn your house down"})
    assert status == 200
    assert body["severity"] in ["High", "Critical"]
    print(f"  ✓ POST /api/pre-analysis → severity='{body['severity']}', abuse='{body['abuse_type']}'")

    # GET /api/admin/cases
    status, body = get("/api/admin/cases")
    assert status == 200
    print(f"  ✓ GET /api/admin/cases → {status} OK, {len(json.loads(body))} cases returned")

    # GET /api/admin/analytics
    status, body = get("/api/admin/analytics")
    assert status == 200
    analytics_data = json.loads(body)
    print(f"  ✓ GET /api/admin/analytics → total_cases={analytics_data['total_cases']}")

    # GET /api/transparency-report
    status, _ = get("/api/transparency-report")
    assert status == 200
    print(f"  ✓ GET /api/transparency-report → {status} OK")

    print("  [PASS] Flask API routes OK\n")

except urllib.error.URLError as e:
    print(f"  [SKIP] Server not running on :5000 — skipping live route tests ({e.reason})")
    print("         Run `python app.py` then re-run this script for full route validation.\n")
except Exception as e:
    print(f"  [FAIL] Route test error: {e}\n")


# ---------- 4. File Structure ----------
print("[4/4] Verifying file structure...")
import os

required_files = [
    "app.py", "ai_engine.py", "db.py",
    "data/train_model.py", "data/model.joblib",
    "static/css/styles.css",
    "static/js/portal.js", "static/js/admin.js",
    "templates/index.html", "templates/admin.html", "templates/api_docs.html",
    "docs/model_card.md", "docs/deployment_guide.md",
    "docs/user_manual.md", "docs/privacy_impact_assessment.md",
]

missing = []
for f in required_files:
    if os.path.exists(f):
        print(f"  ✓ {f}")
    else:
        print(f"  ✗ MISSING: {f}")
        missing.append(f)

if missing:
    print(f"\n  [WARN] {len(missing)} file(s) missing.")
else:
    print("\n  [PASS] All required files present.\n")

print("=" * 60)
print("VERIFICATION COMPLETE")
print("=" * 60)
print("\nNext steps:")
print("  1. Run: python app.py")
print("  2. Open: http://localhost:5000  (Public Portal)")
print("  3. Open: http://localhost:5000/admin  (Moderator Dashboard)")
print("  4. Open: http://localhost:5000/api/docs  (API Reference)")
