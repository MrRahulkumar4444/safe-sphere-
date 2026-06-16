# SafeSphere Moderator User Manual

## Overview

The SafeSphere Moderator Dashboard (`/admin`) is the internal control centre for reviewing AI-flagged cyberbullying reports, taking resolution actions, escalating to law enforcement, and monitoring system health.

---

## 1. Accessing the Dashboard

Navigate to `http://localhost:5000/admin` in your browser. In production, this route is protected by JWT authentication and accessible only to authorised moderator accounts.

---

## 2. Case Queue Tab

### Reading the Case List
Each entry in the queue shows:
- **Tracking Token** — unique anonymised case ID
- **Abuse Type & Platform** — AI-detected category and reported platform
- **SLA Deadline** — coloured red if SLA is breached (past the deadline)
- **Severity Badge** — Critical / High / Medium / Low

> [!IMPORTANT]
> Cases are auto-sorted by severity weight (Critical first) then by submission time. Do not manually re-sort unless investigating specific platforms.

### Filters
Use the **Status** and **Priority** dropdowns to filter the queue:
- `Status: Submitted` — cases awaiting first review (default)
- `Priority: Critical` — immediate response required (15-minute SLA)

### Selecting a Case
Click any case row to load its full dossier in the right panel.

---

## 3. Case Detail Panel

The dossier shows:

| Section                  | Contents                                              |
|--------------------------|-------------------------------------------------------|
| **Victim Profile**       | Decrypted name, contact, IP address                   |
| **Incident Description** | Full report text submitted by victim                  |
| **AI Forensic Insights** | Classification, confidence %, trigger keywords, tags  |
| **Evidence & SLA**       | Attachment links, SLA deadline status                 |
| **Moderator Notes**      | Previous resolution notes (if any)                   |

### SLA Response Times
| Severity  | SLA Target           |
|-----------|----------------------|
| Critical  | ≤ 15 minutes         |
| High      | ≤ 2 hours            |
| Medium    | ≤ 24 hours           |
| Low       | ≤ 24 hours           |

---

## 4. Taking Action

### Resolve a Case
1. Click **✓ Resolve Case**
2. Enter detailed resolution notes (required) — describe what content was reviewed, what action was taken, and outcome
3. Click **Confirm Action**
4. If the case platform is Meta/Google/Twitter, a mock API takedown request is automatically dispatched

### Dismiss a Case
1. Click **🗙 Dismiss Case** if the report is spam, duplicate, or not actionable
2. Enter notes explaining the reason for dismissal
3. Click **Confirm Action**

---

## 5. Law Enforcement Escalation

For Critical severity cases involving:
- Active physical threats with personal information
- Doxxing with evidence of coordinated targeting
- Non-consensual intimate image distribution

**Steps:**
1. Click **🛡 Escalate to Law Enforcement**
2. Review the generated referral package in the modal
3. Click **⬇ Download Package (.txt)** to save the file
4. Transmit securely to the local cyber crime unit or CERT-In

> [!CAUTION]
> Only escalate when the AI severity is High or Critical AND you have independently verified the threat credibility. All escalations are permanently logged in the audit trail.

---

## 6. GDPR / DPDP Erasure (PII Purge)

When a victim requests data deletion under GDPR Article 17 or India DPDP Act 2023:
1. Verify the request is authentic (match tracking token + contact)
2. Click **🗑 GDPR Erasure (PII Purge)** in the case dossier
3. Confirm the warning dialog
4. The name and contact fields are immediately overwritten with "ANONYMOUS"

> [!WARNING]
> This action is **irreversible**. The PII cannot be recovered after erasure. Ensure the request is legitimate before proceeding.

---

## 7. Analytics Tab

The analytics panel shows live metrics:
- **7-Day Complaint Trend** — SVG line chart of daily submission volume
- **Severity Distribution** — Bar chart of case counts per level
- **Platform Heatmap** — Progress bars showing platform abuse concentration
- **AI Model Metrics** — Live precision/recall/F1 from the last training run
- **Bias Audit Status** — Demographic false positive rate summary

---

## 8. Audit Trail Tab

The immutable compliance audit log records every system event:
- Complaint submissions (by System)
- Status updates (by Moderator ID)
- GDPR erasures
- Law enforcement escalations
- Platform API dispatches

This log is read-only and cannot be deleted. It is the legal record of all platform actions.

---

## 9. Common Scenarios

### Scenario A — Critical Threat, Coordinated Campaign
1. Filter by `Priority: Critical` — case appears at top
2. Read AI trace: "Coordinated offender network detected"
3. Click Escalate, download package, send to cyber crime unit
4. Mark as Resolved with notes

### Scenario B — Harassment, Platform Takedown
1. Open case, review description and evidence links
2. Click Resolve, enter notes
3. System auto-dispatches Instagram Safety API request
4. Inform victim via contact field (manually, outside the platform)

### Scenario C — False Positive (Safe content misclassified)
1. Open case, AI confidence < 60% and description appears benign
2. Click Dismiss with notes: "AI false positive — content reviewed manually, no abuse detected"
3. This feeds back into the human-in-the-loop improvement pipeline
