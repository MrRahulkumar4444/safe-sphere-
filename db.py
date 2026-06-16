import sqlite3
import os
import json
from datetime import datetime, timedelta
import secrets
from cryptography.fernet import Fernet

DB_PATH = "data/safesphere.db"
KEY_PATH = "data/key.key"

# 1. Encryption Key Management
def get_encryption_key():
    """Retrieves or creates an AES key for encrypting PII at rest."""
    os.makedirs("data", exist_ok=True)
    if os.path.exists(KEY_PATH):
        with open(KEY_PATH, "rb") as key_file:
            return key_file.read()
    else:
        key = Fernet.generate_key()
        with open(KEY_PATH, "wb") as key_file:
            key_file.write(key)
        return key

FERNET_KEY = get_encryption_key()
fernet = Fernet(FERNET_KEY)

def encrypt_val(val: str) -> str:
    """Encrypts a string using AES-256 (Fernet). Returns a string token."""
    if not val:
        return ""
    return fernet.encrypt(val.encode()).decode()

def decrypt_val(token: str) -> str:
    """Decrypts a Fernet token. Returns the original string."""
    if not token or token == "ANONYMOUS":
        return token
    try:
        return fernet.decrypt(token.encode()).decode()
    except Exception:
        return "[Decryption Failed]"

# 2. Database Initialization
def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initializes the SQLite database schema."""
    os.makedirs("data", exist_ok=True)
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Cases table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS cases (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        tracking_token TEXT UNIQUE,
        encrypted_name TEXT,
        encrypted_contact TEXT,
        platform TEXT,
        abuse_type TEXT,
        description TEXT,
        evidence_links TEXT,
        severity_self TEXT,
        severity_ai TEXT,
        confidence_score REAL,
        explanation TEXT,
        tags TEXT,
        status TEXT,
        created_at TEXT,
        resolved_at TEXT,
        sla_deadline TEXT,
        sla_status TEXT,
        moderator_notes TEXT,
        ip_address TEXT
    )
    """)
    
    # Audit logs table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS audit_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        moderator_id TEXT,
        action TEXT,
        case_id INTEGER,
        timestamp TEXT,
        details TEXT
    )
    """)
    
    conn.commit()
    conn.close()

# 3. Case Submission & Retrieval Functions
def create_case(
    name: str,
    contact: str,
    platform: str,
    abuse_type: str,
    description: str,
    evidence_links: list,
    severity_self: str,
    severity_ai: str,
    confidence_score: float,
    explanation: str,
    tags: list,
    ip_address: str
) -> str:
    """Creates a new complaint case in the database."""
    tracking_token = secrets.token_hex(8)  # 16-character unique tracking code
    created_at = datetime.utcnow()
    
    # Calculate SLA Deadline based on AI Severity Scoring
    # Critical: 15 min, High: 2 hours, Medium/Low: 24 hours
    if severity_ai == "Critical":
        sla_delta = timedelta(minutes=15)
    elif severity_ai == "High":
        sla_delta = timedelta(hours=2)
    else:
        sla_delta = timedelta(hours=24)
        
    sla_deadline = (created_at + sla_delta).isoformat()
    created_at_str = created_at.isoformat()
    
    enc_name = encrypt_val(name) if name else "ANONYMOUS"
    enc_contact = encrypt_val(contact) if contact else "ANONYMOUS"
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
    INSERT INTO cases (
        tracking_token, encrypted_name, encrypted_contact, platform, abuse_type,
        description, evidence_links, severity_self, severity_ai, confidence_score,
        explanation, tags, status, created_at, sla_deadline, sla_status, ip_address
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        tracking_token, enc_name, enc_contact, platform, abuse_type,
        description, json.dumps(evidence_links), severity_self, severity_ai, confidence_score,
        explanation, json.dumps(tags), "Submitted", created_at_str, sla_deadline, "Active", ip_address
    ))
    
    case_id = cursor.lastrowid
    conn.commit()
    
    # Log the submission creation
    cursor.execute("""
    INSERT INTO audit_logs (moderator_id, action, case_id, timestamp, details)
    VALUES (?, ?, ?, ?, ?)
    """, ("System", "Complaint Submitted", case_id, created_at_str, f"New case filed on {platform} for {abuse_type} with AI severity {severity_ai}."))
    
    conn.commit()
    conn.close()
    
    return tracking_token

def get_case_by_token(token: str) -> dict:
    """Fetches a case's public status tracker details."""
    conn = get_db_connection()
    row = conn.execute("SELECT id, tracking_token, platform, abuse_type, severity_ai, status, created_at, resolved_at FROM cases WHERE tracking_token = ?", (token,)).fetchone()
    conn.close()
    if not row:
        return None
    return dict(row)

def get_case_for_moderation(case_id: int) -> dict:
    """Fetches detailed case details including decrypted PII fields."""
    conn = get_db_connection()
    row = conn.execute("SELECT * FROM cases WHERE id = ?", (case_id,)).fetchone()
    conn.close()
    if not row:
        return None
    
    data = dict(row)
    # Decrypt name and contact
    data["name"] = decrypt_val(data["encrypted_name"]) if data["encrypted_name"] else ""
    data["contact"] = decrypt_val(data["encrypted_contact"]) if data["encrypted_contact"] else ""
    # Parse JSON list fields
    data["evidence_links"] = json.loads(data["evidence_links"]) if data["evidence_links"] else []
    data["tags"] = json.loads(data["tags"]) if data["tags"] else []
    
    return data

def get_all_cases(status_filter: str = None, priority_filter: str = None) -> list:
    """Retrieves all cases in priority order: Critical/High/Medium/Low, then created_at asc."""
    conn = get_db_connection()
    query = "SELECT id, tracking_token, platform, abuse_type, severity_ai, status, created_at, sla_deadline, sla_status FROM cases"
    params = []
    
    conditions = []
    if status_filter:
        conditions.append("status = ?")
        params.append(status_filter)
    if priority_filter:
        conditions.append("severity_ai = ?")
        params.append(priority_filter)
        
    if conditions:
        query += " WHERE " + " AND ".join(conditions)
        
    # Order by severity level weight (Critical -> High -> Medium -> Low), then created_at
    query += """
    ORDER BY 
      CASE severity_ai 
        WHEN 'Critical' THEN 1 
        WHEN 'High' THEN 2 
        WHEN 'Medium' THEN 3 
        WHEN 'Low' THEN 4 
        ELSE 5 
      END ASC, 
      created_at ASC
    """
    
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]

# 4. Moderator Actions & Audit Logging
def update_case_status(case_id: int, status: str, notes: str, moderator_id: str = "Moderator_1") -> bool:
    """Updates status of a case and logs the auditor action."""
    now_str = datetime.utcnow().isoformat()
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Check if case exists
    row = cursor.execute("SELECT status FROM cases WHERE id = ?", (case_id,)).fetchone()
    if not row:
        conn.close()
        return False
        
    resolved_at_str = now_str if status in ["Resolved", "Dismissed"] else None
    
    cursor.execute("""
    UPDATE cases 
    SET status = ?, moderator_notes = ?, resolved_at = ?, sla_status = ?
    WHERE id = ?
    """, (status, notes, resolved_at_str, "Resolved" if resolved_at_str else "Active", case_id))
    
    # Add audit log entry
    cursor.execute("""
    INSERT INTO audit_logs (moderator_id, action, case_id, timestamp, details)
    VALUES (?, ?, ?, ?, ?)
    """, (moderator_id, f"Status Updated to {status}", case_id, now_str, f"Moderator left notes: {notes}"))
    
    conn.commit()
    conn.close()
    return True

def add_audit_log(moderator_id: str, action: str, case_id: int, details: str):
    """Manually adds a log entry for audits."""
    now_str = datetime.utcnow().isoformat()
    conn = get_db_connection()
    conn.execute("""
    INSERT INTO audit_logs (moderator_id, action, case_id, timestamp, details)
    VALUES (?, ?, ?, ?, ?)
    """, (moderator_id, action, case_id, now_str, details))
    conn.commit()
    conn.close()

def get_audit_logs() -> list:
    """Fetches all moderator actions audit trail, newest first."""
    conn = get_db_connection()
    rows = conn.execute("SELECT * FROM audit_logs ORDER BY timestamp DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]

# 5. Right to Erasure & Data Retention Policies
def erase_case_pii(case_id: int, moderator_id: str = "Admin") -> bool:
    """Compliance with GDPR Article 17 (Right to Erasure) & India DPDP Act 2023. Purges user PII."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    row = cursor.execute("SELECT id FROM cases WHERE id = ?", (case_id,)).fetchone()
    if not row:
        conn.close()
        return False
        
    cursor.execute("""
    UPDATE cases 
    SET encrypted_name = 'ANONYMOUS', encrypted_contact = 'ANONYMOUS' 
    WHERE id = ?
    """, (case_id,))
    
    now_str = datetime.utcnow().isoformat()
    cursor.execute("""
    INSERT INTO audit_logs (moderator_id, action, case_id, timestamp, details)
    VALUES (?, ?, ?, ?, ?)
    """, (moderator_id, "GDPR Right to Erasure Triggered", case_id, now_str, "User personal details (name, contact) have been permanently wiped at their request."))
    
    conn.commit()
    conn.close()
    return True

# 6. Graph & Analytics Engine Queries
def get_recent_offender_activity(ip_address: str, contact_value: str = None) -> dict:
    """
    Graph / Network analysis helper.
    Checks how many complaints are linked to this IP or Contact value in the past 24 hours.
    Returns offender metrics to check targeting campaigns.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    one_day_ago = (datetime.utcnow() - timedelta(days=1)).isoformat()
    
    # Check IP submission volume
    ip_count = 0
    if ip_address:
        ip_count = cursor.execute("SELECT COUNT(*) FROM cases WHERE ip_address = ? AND created_at > ?", (ip_address, one_day_ago)).fetchone()[0]
        
    # Check if contact matches (decrypting contacts in memory to check match, or by exact enc matches if same Fernet salts)
    # Since Fernet generates different tokens for the same value, we fetch all cases in the last 24h and compare
    contact_count = 0
    if contact_value:
        recent_cases = cursor.execute("SELECT encrypted_contact FROM cases WHERE created_at > ?", (one_day_ago,)).fetchall()
        for r in recent_cases:
            dec_val = decrypt_val(r[0])
            if dec_val == contact_value:
                contact_count += 1
                
    conn.close()
    return {
        "ip_count": ip_count,
        "contact_count": contact_count,
        "is_coordinated": ip_count >= 3 or contact_count >= 3
    }

def get_analytics_summary() -> dict:
    """Calculates general statistics, platform distributions, severity summaries, and resolution rates."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    total = cursor.execute("SELECT COUNT(*) FROM cases").fetchone()[0]
    if total == 0:
        conn.close()
        return {
            "total_cases": 0,
            "resolved_cases": 0,
            "pending_cases": 0,
            "resolution_rate": 0.0,
            "severity_distribution": {},
            "platform_distribution": {},
            "trends": []
        }
        
    resolved = cursor.execute("SELECT COUNT(*) FROM cases WHERE status IN ('Resolved', 'Dismissed')").fetchone()[0]
    pending = total - resolved
    res_rate = (resolved / total) * 100
    
    # Severity distribution
    sevs = cursor.execute("SELECT severity_ai, COUNT(*) FROM cases GROUP BY severity_ai").fetchall()
    sev_dist = {s[0]: s[1] for s in sevs}
    
    # Platform distribution
    plats = cursor.execute("SELECT platform, COUNT(*) FROM cases GROUP BY platform").fetchall()
    plat_dist = {p[0]: p[1] for p in plats}
    
    # Abuse categories distribution
    cats = cursor.execute("SELECT abuse_type, COUNT(*) FROM cases GROUP BY abuse_type").fetchall()
    cat_dist = {c[0]: c[1] for c in cats}
    
    # Monthly / Weekly trends (Last 7 days count)
    trends = []
    for i in range(6, -1, -1):
        day = (datetime.utcnow() - timedelta(days=i)).strftime("%Y-%m-%d")
        day_start = day + "T00:00:00"
        day_end = day + "T23:59:59"
        count = cursor.execute("SELECT COUNT(*) FROM cases WHERE created_at BETWEEN ? AND ?", (day_start, day_end)).fetchone()[0]
        trends.append({"date": day, "count": count})
        
    # Check SLA violations
    sla_violations = cursor.execute("SELECT COUNT(*) FROM cases WHERE status = 'Submitted' AND datetime(sla_deadline) < datetime('now')").fetchone()[0]
    
    conn.close()
    return {
        "total_cases": total,
        "resolved_cases": resolved,
        "pending_cases": pending,
        "resolution_rate": round(res_rate, 1),
        "severity_distribution": sev_dist,
        "platform_distribution": plat_dist,
        "abuse_distribution": cat_dist,
        "sla_violations": sla_violations,
        "trends": trends
    }
