# SafeSphere Privacy Impact Assessment

## Document Metadata

| Property       | Value                         |
|----------------|-------------------------------|
| **Version**    | 1.0                           |
| **Date**       | June 2026                     |
| **Scope**      | SafeSphere Platform (MVP)     |
| **Applicable Laws** | GDPR (EU), India DPDP Act 2023 |

---

## 1. Data Collected & Purpose

| Data Item              | Purpose                               | Stored? | Encrypted? | Retention     |
|------------------------|---------------------------------------|---------|------------|---------------|
| Name (optional)        | Victim identification for follow-up   | Yes     | AES-256 (Fernet) | 90 days active |
| Email / Phone (optional) | Case update notifications           | Yes     | AES-256 (Fernet) | 90 days active |
| Incident description   | AI abuse classification               | Yes     | No (pseudonymised by token) | 90 days active |
| Evidence URLs / files  | Forensic review                       | Yes     | No         | 90 days active |
| IP Address             | Graph/Network abuse pattern detection | Yes     | No         | Purged at resolution |
| Tracking Token         | Anonymous case tracking               | Yes     | No (random hex, no PII link) | 1 year archived |

---

## 2. Legal Basis for Processing

Under **GDPR Article 6(1)(e)** — processing necessary for a task carried out in the public interest (cybercrime prevention and public safety).

Under **India DPDP Act 2023 Section 4(1)(b)** — legitimate use for purposes of prevention of offences and cybersecurity.

**Anonymous mode:** When name and contact are left blank, zero PII is stored. IP addresses used for graph analysis are purged within 24 hours after a case is marked resolved.

---

## 3. Data Subject Rights

| Right                           | Implementation                                   |
|---------------------------------|--------------------------------------------------|
| Right of Access (GDPR Art. 15)  | Victim can query case status via tracking token  |
| Right to Erasure (GDPR Art. 17) | Admin → GDPR Erase button overwrites name/contact with "ANONYMOUS" |
| Right to Rectification (Art. 16)| Contact SafeSphere admin with tracking token to update details |
| Right to Object (Art. 21)       | Anonymous filing mode; case can be withdrawn via admin portal |
| Data Portability (Art. 20)      | Admin can export case JSON on request            |

---

## 4. Data Retention Policy

| Phase          | Duration   | Action                                   |
|----------------|------------|------------------------------------------|
| Active case    | 90 days    | Full record including PII (encrypted)    |
| Archived case  | +1 year    | PII purged; incident hash retained for statistical use |
| Permanent purge | After 1 year | Complete record deletion from DB     |

---

## 5. Encryption Standards

- **At Rest:** AES-256 via Python Cryptography library (Fernet symmetric key). Key stored in `data/key.key` — in production, replace with AWS KMS or HashiCorp Vault.
- **In Transit:** TLS 1.3 enforced on all API endpoints via reverse proxy (Nginx / Cloudflare) in production deployment.
- **Key Rotation:** Encryption key should be rotated every 90 days. All existing PII must be re-encrypted before old key is destroyed.

---

## 6. Third-Party Data Sharing

| Recipient              | Data Shared                          | Legal Basis                        |
|------------------------|--------------------------------------|------------------------------------|
| Law Enforcement        | Full case dossier (on escalation only) | Legal obligation / Vital interests |
| Platform APIs (Meta, Google, Twitter) | Incident reference and evidence URLs | Legitimate interest (safety) |
| No advertising or analytics third parties | — | N/A |

---

## 7. Risk Assessment

| Risk                              | Likelihood | Impact   | Mitigation                          |
|-----------------------------------|------------|----------|-------------------------------------|
| Unauthorised access to PII        | Medium     | High     | AES-256 encryption, JWT auth in production |
| AI false-positive flags a victim  | Low        | High     | Human moderator review required before action |
| Key file (`key.key`) compromise   | Low        | Critical | Move to KMS in production; restrict file permissions |
| Breach of evidence URLs           | Medium     | Medium   | URLs are not encrypted; consider hashing for storage |
| Bias-driven misclassification     | Low        | High     | Bias audit on every model retrain; human-in-the-loop |

---

## 8. Penetration Testing Checklist (Pre-Launch)

- [ ] SQL injection on all form fields
- [ ] CSRF protection on all POST endpoints
- [ ] JWT token forgery / privilege escalation
- [ ] File upload path traversal (evidence_file field)
- [ ] Rate limiting on `/api/submit-complaint` (prevent spam floods)
- [ ] AES key exposure in logs or error messages
- [ ] Admin route access without authentication
