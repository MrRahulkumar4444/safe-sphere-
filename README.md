# 🛡 SafeSphere — AI-Powered Cyberbullying Detection System

[![Python](https://img.shields.io/badge/Python-3.13-blue)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask-3.1.3-lightgrey)](https://flask.palletsprojects.com)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-1.9.0-orange)](https://scikit-learn.org)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)

SafeSphere is an end-to-end AI-powered cyberbullying detection and complaint management platform. It allows victims to report cross-platform online abuse, provides real-time AI pre-analysis feedback, and gives moderators a powerful dashboard to review, escalate, and resolve cases — all with GDPR/DPDP compliance built in.

---

## 🚀 Quick Start

```bash
# 1. Clone the repository
git clone https://github.com/MrRahulkumar4444/safe-sphere-.git
cd safe-sphere-

# 2. Install dependencies
pip install -r requirements.txt

# 3. Train the AI model (first time only)
python data/train_model.py

# 4. Run the server
python app.py
```

Open **http://localhost:5000** in your browser.

---

## 🌐 Pages

| URL | Description |
|-----|-------------|
| `http://localhost:5000` | Public Complaint Portal |
| `http://localhost:5000/admin` | Moderator Dashboard |
| `http://localhost:5000/api/docs` | REST API Documentation |
| `http://localhost:5000/api/transparency-report` | Public Transparency Report |

---

## ✨ Features

### Public Portal
- 🌍 **Multilingual** — English & Hindi toggle
- 🤖 **Live AI Analysis** — real-time abuse detection as you type (debounced 500ms)
- 🔒 **Anonymous Filing** — zero PII stored in anonymous mode
- 📍 **Case Tracker** — timeline view (Submitted → Under Review → Resolved)

### AI Detection Engine (3 Layers)
- **Layer 1 — NLP:** TF-IDF + Logistic Regression classifier (5 categories: hate speech, threat, harassment, manipulation, safe)
- **Layer 2 — Graph:** Coordinated targeting and repeat offender detection
- **Layer 3 — Multimodal:** Evidence file analysis (deepfakes, NCII, platform leaks)
- **F1 Score: 99.1%** | **Bias FPR: 1.8%** (target < 3%)

### Moderator Dashboard
- 📋 Priority-sorted case queue (Critical → High → Medium → Low)
- 🔑 On-the-fly AES-256 PII decryption for authorised moderators
- 📊 Live SVG analytics charts (7-day trend, platform heatmap, severity distribution)
- 🛡 Law enforcement referral package generator (downloadable `.txt`)
- 🗑 GDPR Article 17 / India DPDP Act 2023 right-to-erasure (one-click PII purge)
- 📜 Immutable compliance audit trail

---

## 🏗 Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3.13 + Flask 3.1 |
| ML Model | scikit-learn (TF-IDF + Logistic Regression) |
| Database | SQLite (PostgreSQL-ready via SQLAlchemy) |
| Encryption | AES-256 via Python `cryptography` (Fernet) |
| Frontend | Vanilla HTML5 + CSS3 + ES6 JS (glassmorphism dark theme) |

---

## 📂 Project Structure

```
safesphere/
├── app.py                    # Flask backend (10 REST endpoints)
├── ai_engine.py              # 3-layer AI detection engine
├── db.py                     # SQLite + AES-256 database layer
├── verify_system.py          # Automated test suite
├── requirements.txt
│
├── data/
│   ├── train_model.py        # Synthetic dataset + bias audit + training
│   └── model.joblib          # Trained model artifact (auto-generated)
│
├── static/
│   ├── css/styles.css        # Dark glassmorphism design system
│   └── js/
│       ├── portal.js         # Public portal (multilingual, live AI)
│       └── admin.js          # Moderator UI (charts, modals, GDPR)
│
├── templates/
│   ├── index.html            # Public complaint portal
│   ├── admin.html            # Moderator dashboard
│   └── api_docs.html         # API reference (Swagger-style)
│
└── docs/
    ├── model_card.md         # AI model card + bias audit results
    ├── deployment_guide.md   # Docker + cloud deployment guide
    ├── user_manual.md        # Moderator operations manual
    └── privacy_impact_assessment.md  # GDPR + DPDP compliance
```

---

## 🔐 Security & Compliance

- **AES-256 encryption at rest** for all PII (name, contact)
- **TLS 1.3** in transit (via Nginx/Cloudflare in production)
- **GDPR Article 17** right-to-erasure implemented
- **India DPDP Act 2023** compliant
- **90-day active / 1-year archive** data retention policy
- Immutable audit log for all moderator actions

---

## 📊 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Public portal |
| `POST` | `/api/pre-analysis` | Real-time typing AI feedback |
| `POST` | `/api/submit-complaint` | File an incident report |
| `GET` | `/api/cases/:token` | Public case status tracker |
| `GET` | `/api/admin/cases` | Moderator case queue |
| `GET` | `/api/admin/cases/:id` | Full case dossier (decrypted) |
| `POST` | `/api/admin/action` | Resolve / dismiss a case |
| `POST` | `/api/admin/escalate` | Generate LE referral package |
| `POST` | `/api/admin/erase-pii` | GDPR right-to-erasure |
| `GET` | `/api/admin/analytics` | Dashboard metrics |
| `GET` | `/api/transparency-report` | Public transparency page |

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

---

*Built with ❤️ for a safer internet.*
