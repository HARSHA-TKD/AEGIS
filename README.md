# 🛡️ AEGIS — Secure Code Review Platform

<div align="center">

### SECURE CODE REVIEW • VULNERABILITY INTELLIGENCE • AI-ASSISTED REMEDIATION

**Identify. Analyze. Secure.**

An integrated security platform combining automated code analysis, vulnerability management, phishing detection, and AI-powered remediation guidance.

[![GitHub Repository](https://img.shields.io/badge/GitHub-AEGIS-181717?style=for-the-badge&logo=github)](https://github.com/HARSHA-TKD/AEGIS)
[![MIT License](https://img.shields.io/badge/License-MIT-orange?style=for-the-badge&logo=opensourceinitiative&logoColor=white)](https://github.com/HARSHA-TKD/AEGIS/blob/main/LICENSE)
[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)

[![React](https://img.shields.io/badge/React-Frontend-61DAFB?style=for-the-badge&logo=react&logoColor=black)](https://react.dev/)
[![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?style=for-the-badge&logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Database-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![Ollama](https://img.shields.io/badge/Ollama-Local_AI-black?style=for-the-badge&logo=ollama&logoColor=white)](https://ollama.com/)

[**Repository**](https://github.com/HARSHA-TKD/AEGIS) · [**Report an Issue**](https://github.com/HARSHA-TKD/AEGIS/issues) · [**Explore the Code**](https://github.com/HARSHA-TKD/AEGIS/tree/main)

</div>

---

## 📌 Table of Contents

- [Overview](#-overview)
- [Core Features](#-core-features)
- [Security Scanning Engines](#-security-scanning-engines)
- [Platform Architecture](#-platform-architecture)
- [Technology Stack](#-technology-stack)
- [Project Structure](#-project-structure)
- [Installation](#-installation)
- [Configuration](#-configuration)
- [Running AEGIS](#-running-aegis)
- [API Reference](#-api-reference)
- [Testing](#-testing)
- [Theme & Interface](#-theme--interface)
- [Security Considerations](#-security-considerations)
- [Contributing](#-contributing)
- [License](#-license)

---

## 🔍 Overview

Modern software applications face increasingly complex security challenges, including vulnerable dependencies, exposed credentials, insecure configurations, and malicious URLs.

**AEGIS** addresses these challenges through a centralized security platform that integrates multiple security analysis tools with vulnerability intelligence and AI-assisted remediation.

Rather than relying on isolated security tools, AEGIS brings essential security workflows together in one environment.

### What AEGIS Offers

- Automated security analysis using multiple scanning engines.
- Source code and GitHub repository scanning.
- Centralized vulnerability intelligence and CVE/EPSS tracking.
- Phishing email and suspicious URL analysis.
- AI-assisted vulnerability explanations and remediation guidance.
- JWT authentication and Role-Based Access Control.
- Administrative audit logging and verification.
- Security dashboards, reports, and scan history.

---

## ✨ Core Features

### 01. Automated Security Scanning

Identify potential security weaknesses through integrated scanning engines.

- Multi-engine security analysis.
- Source code and GitHub repository scanning.
- Vulnerability detection and risk scoring.
- Sequential and parallel scanner execution.
- Centralized scan results.
- Security assessment workflows.

### 02. Vulnerability Intelligence

Stay informed about emerging cybersecurity threats.

- CVE vulnerability tracking.
- EPSS-based risk intelligence.
- Severity-based filtering.
- Daily cybersecurity news aggregation through RSS.
- Exploited vulnerability highlighting.
- Intelligence synchronization.

### 03. Phishing & URL Analysis

Analyze suspicious emails and URLs using heuristic detection and AI-assisted analysis.

- Email content analysis.
- URL inspection.
- Suspicious pattern identification.
- Extraction of URLs and email addresses.
- Risk scoring and verdict categorization.
- AI-assisted analysis of subtle indicators.

### 04. AI Security Assistant

Integrated AI assistance powered by Ollama.

**Default Model:** `qwen2.5-coder:1.5b`

Capabilities:

- Vulnerability explanations.
- Fix guidance and remediation recommendations.
- Context-aware security assistance.
- Workspace snapshot-based responses.
- Local AI inference through Ollama.

### 05. Security Dashboard & Reporting

Centralize security information through an interactive dashboard.

- Security posture metrics.
- Vulnerability summaries.
- Scan history.
- Project security views.
- Report generation.
- Report scheduling.

### 06. Authentication & Access Control

Protect platform resources through authentication and authorization controls.

- JWT-based authentication.
- User registration and login.
- Role-Based Access Control (RBAC).
- Administrative vault.
- Admin audit logging.
- Audit verification.

**Supported Roles**

| Role | Access Level |
|---|---|
| Owner | Owner-level access |
| Admin | Administrative access |
| Analyst | Security analysis access |
| Viewer | Read-oriented access |

### 07. Modern User Interface

- React + Vite frontend.
- Responsive interface.
- Dark mode.
- Four accent palettes.
- Centralized settings and theme controls.

---

## 🔐 Security Scanning Engines

AEGIS integrates established security tools to provide coverage across different security testing categories.

| Tool | Purpose |
|---|---|
| [Semgrep](https://semgrep.dev/) | Static Application Security Testing |
| [Checkov](https://www.checkov.io/) | Infrastructure-as-Code security analysis |
| [Trivy](https://trivy.dev/) | Vulnerability and configuration scanning |
| [Gitleaks](https://github.com/gitleaks/gitleaks) | Secret and credential detection |
| [OWASP ZAP](https://www.zaproxy.org/) | Web application security testing |

### Integrated Security Technologies

[![Semgrep](https://img.shields.io/badge/Semgrep-Static_Analysis-31C48D?style=flat-square)](https://semgrep.dev/)
[![Checkov](https://img.shields.io/badge/Checkov-IaC_Security-6C63FF?style=flat-square)](https://www.checkov.io/)
[![Trivy](https://img.shields.io/badge/Trivy-Vulnerability_Scanning-1904DA?style=flat-square)](https://trivy.dev/)
[![Gitleaks](https://img.shields.io/badge/Gitleaks-Secret_Detection-DC3545?style=flat-square)](https://github.com/gitleaks/gitleaks)
[![OWASP ZAP](https://img.shields.io/badge/OWASP_ZAP-Web_Security-00549E?style=flat-square)](https://www.zaproxy.org/)

Each scanner contributes a different perspective to the overall security analysis process.

---

## 🏗️ Platform Architecture

AEGIS follows a modular client-server architecture.

### High-Level Architecture

```mermaid
flowchart TD
    A["React + Vite Frontend"] --> B["FastAPI Backend"]

    B --> C["Authentication & RBAC"]
    B --> D["Security Scanning Services"]
    B --> E["Vulnerability Intelligence"]
    B --> F["Phishing Analysis"]
    B --> G["AI Assistant"]
    B --> H["Audit & Reporting"]

    D --> I["Semgrep"]
    D --> J["Checkov"]
    D --> K["Trivy"]
    D --> L["Gitleaks"]
    D --> M["OWASP ZAP"]

    E --> N["CVE / EPSS / RSS"]
    G --> O["Ollama"]

    B --> P[("PostgreSQL")]
```

### Architecture Components

| Component | Responsibility |
|---|---|
| Frontend | User interface and platform interaction |
| API Layer | Request handling and API routing |
| Core Services | Authentication, configuration and dependencies |
| Security Services | Scanner orchestration and analysis |
| Database | Persistent application data |
| AI Integration | Local AI-assisted security guidance |

---

## 🧰 Technology Stack

### Frontend

<div align="left">

[![React](https://img.shields.io/badge/React-61DAFB?style=for-the-badge&logo=react&logoColor=black)](https://react.dev/)
[![Vite](https://img.shields.io/badge/Vite-646CFF?style=for-the-badge&logo=vite&logoColor=white)](https://vite.dev/)
[![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?style=for-the-badge&logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![CSS](https://img.shields.io/badge/CSS-663399?style=for-the-badge&logo=css&logoColor=white)](https://developer.mozilla.org/en-US/docs/Web/CSS/)

</div>

### Backend

[![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-D71F00?style=for-the-badge&logo=sqlalchemy&logoColor=white)](https://www.sqlalchemy.org/)
[![Pydantic](https://img.shields.io/badge/Pydantic-E92063?style=for-the-badge)](https://docs.pydantic.dev/)

### Database & Migrations

[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![Alembic](https://img.shields.io/badge/Alembic-Database_Migrations-555555?style=for-the-badge)](https://alembic.sqlalchemy.org/)

### AI Integration

[![Ollama](https://img.shields.io/badge/Ollama-Local_AI-black?style=for-the-badge&logo=ollama&logoColor=white)](https://ollama.com/)

### Security & Testing

[![Semgrep](https://img.shields.io/badge/Semgrep-31C48D?style=for-the-badge)](https://semgrep.dev/)
[![Trivy](https://img.shields.io/badge/Trivy-1904DA?style=for-the-badge)](https://trivy.dev/)
[![Gitleaks](https://img.shields.io/badge/Gitleaks-DC3545?style=for-the-badge)](https://github.com/gitleaks/gitleaks)
[![OWASP ZAP](https://img.shields.io/badge/OWASP_ZAP-00549E?style=for-the-badge)](https://www.zaproxy.org/)
[![Pytest](https://img.shields.io/badge/Pytest-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white)](https://pytest.org/)

---

## 📁 Project Structure

```text
AEGIS_ORG/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── db/
│   │   ├── models/
│   │   ├── schemas/
│   │   └── services/
│   │
│   ├── alembic/
│   ├── scripts/
│   ├── seed/
│   ├── tests/
│   ├── requirements.txt
│   └── .env.example
│
├── database/
│   ├── alembic/
│   ├── db/
│   └── models/
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── lib/
│   │   ├── pages/
│   │   ├── data/
│   │   └── styles/
│   │
│   ├── package.json
│   ├── vite.config.ts
│   └── .env.example
│
├── scripts/
│   └── browser_smoke.py
│
├── .gitignore
└── README.md
```

---

## 📦 Installation

### Prerequisites

Ensure the following dependencies are installed:

| Dependency | Minimum Requirement |
|---|---|
| Python | 3.11+ |
| Node.js | 18+ |
| PostgreSQL | 15+ |
| npm / pnpm | Compatible package manager |
| Ollama | Optional, for AI assistance |

The security scanning engines must also be installed and available in the execution environment for their respective scanning capabilities.

### 1. Clone the Repository

```bash
git clone https://github.com/HARSHA-TKD/AEGIS.git
cd AEGIS
```

### 2. Backend Setup

```bash
cd backend

python -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt
```

Configure the backend environment variables before running database migrations.

Start the development database:

```bash
./scripts/dev_db.sh start
```

Run database migrations:

```bash
alembic upgrade head
```

### 3. Frontend Setup

Open a separate terminal:

```bash
cd AEGIS/frontend

npm install
```

Configure the frontend environment:

```bash
cp .env.example .env
```

Set the API URL:

```env
VITE_API_URL=http://127.0.0.1:8000
```

---

## ⚙️ Configuration

AEGIS uses environment variables to manage application settings and integrations.

### Backend Environment

Create a `.env` file inside the `backend/` directory.

```env
ADMIN_VAULT_CODE=your_base64_encoded_code
ADMIN_ACCENT_KEY=your_secret_key

API_PREFIX=/api
APP_NAME=AEGIS API
ENVIRONMENT=development

DATABASE_URL=postgresql+psycopg://user:password@localhost:5432/aegis

ENABLE_SCHEDULER=true

AI_ENABLED=true
AI_PROVIDER=ollama
AI_BASE_URL=http://127.0.0.1:11434
AI_MODEL=qwen2.5-coder:1.5b
AI_TIMEOUT_SECONDS=120
AI_TEMPERATURE=0.3
```

### Frontend Environment

Create a `.env` file inside the `frontend/` directory.

```env
VITE_API_URL=http://127.0.0.1:8000
```

**Important:**

- Replace example credentials and database values with your actual local configuration.
- Never commit `.env` files, passwords, API keys, or sensitive credentials to version control.
- Keep administrative secrets private.

---

## 🚀 Running AEGIS

### Start the Backend

```bash
cd backend

source .venv/bin/activate

export PATH="/home/harsha/.local/bin:/home/harsha/.local/usr/bin:$PATH"

uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Start the Frontend

Open another terminal:

```bash
cd frontend

npm run dev
```

Alternatively:

```bash
./node_modules/.bin/vite --host 0.0.0.0 --port 5173
```

### Access the Application

| Service | URL |
|---|---|
| Frontend | http://localhost:5173/ |
| Backend Health | http://127.0.0.1:8000/health |
| API Documentation | http://127.0.0.1:8000/docs |

---

## 🔌 API Reference

AEGIS exposes API endpoints for authentication, scanning, intelligence, phishing analysis, auditing, and AI assistance.

| Endpoint | Purpose |
|---|---|
| `/health` | Application health check |
| `/api/auth/login` | User authentication |
| `/api/auth/register` | User registration |
| `/api/scanners` | Scanner information |
| `/api/scans/target` | Target scanning |
| `/api/intel` | Vulnerability intelligence |
| `/api/intel/sync` | Intelligence synchronization |
| `/api/intel/news` | Cybersecurity news |
| `/api/intel/news/sync` | News synchronization |
| `/api/phishing/analyze` | Phishing analysis |
| `/api/audit` | Audit records |
| `/api/audit/verify` | Audit verification |
| `/api/assistant/chat` | AI assistant interaction |
| `/api/assistant/status` | AI assistant status |

For detailed request schemas, response formats, and interactive API exploration, start the backend and visit:

**http://127.0.0.1:8000/docs**

---

## 🧪 Testing

AEGIS includes backend testing, frontend validation, and browser smoke testing workflows.

### Backend Tests

```bash
cd backend

source .venv/bin/activate

export PATH="/home/harsha/.local/bin:/home/harsha/.local/usr/bin:$PATH"

pytest -q
```

### Frontend Type Checking

```bash
cd frontend

./node_modules/.bin/tsc --noEmit
```

### Frontend Production Build

```bash
./node_modules/.bin/vite build
```

### Browser Smoke Tests

```bash
cd AEGIS

python3 scripts/browser_smoke.py
```

---

## 🌙 Theme & Interface

AEGIS provides a dark interface with customizable accent palettes.

| Theme | Description |
|---|---|
| 🟠 Orange | Default accent |
| 🔵 Blue | Blue accent |
| ⚫ Graphite | Neutral accent |
| 🟢 Teal | Teal accent |

Users can switch between available accent palettes through the Settings page.

---

## 🔒 Security Considerations

Security is a core design consideration of AEGIS.

- JWT-based authentication.
- Role-based access control.
- Administrative audit logging.
- Audit verification functionality.
- Environment-based secret configuration.
- Integrated vulnerability detection.
- Responsible vulnerability disclosure.

### Responsible Disclosure

If you discover a security vulnerability in AEGIS, please report it responsibly rather than publicly disclosing exploitable details.

Do not include real credentials, private keys, production secrets, or sensitive user information in bug reports.

---

## 🤝 Contributing

Contributions, improvements, and bug reports are welcome.

### Contribution Workflow

**1. Fork the repository.**

**2. Create a feature branch.**

```bash
git checkout -b feature/your-feature
```

**3. Implement your changes.**

**4. Run the relevant backend and frontend tests.**

**5. Commit your changes.**

```bash
git commit -m "Add feature"
```

**6. Push your branch.**

```bash
git push origin feature/your-feature
```

**7. Open a Pull Request.**

Please ensure changes are properly tested and documented before submitting a contribution.

---

## 📄 License

This project is licensed under the **MIT License**.

See the [LICENSE](https://github.com/HARSHA-TKD/AEGIS/blob/main/LICENSE) file for additional details.

---

<div align="center">

# 🛡️ AEGIS

### SECURE CODE REVIEW PLATFORM

**Identify. Analyze. Secure.**

*Building a more secure software development environment.*

[![GitHub](https://img.shields.io/badge/Explore_on_GitHub-HARSHA--TKD%2FAEGIS-181717?style=for-the-badge&logo=github)](https://github.com/HARSHA-TKD/AEGIS)

**Made with a focus on Application Security.**

</div>
