

# 🛡️ AEGIS
### AI-Powered Security Analysis & Vulnerability Intelligence Platform

**Secure Code Review • Vulnerability Intelligence • AI-Assisted Remediation**

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/FastAPI-Backend-009688?style=for-the-badge&logo=fastapi&logoColor=white" />
  <img src="https://img.shields.io/badge/React-Frontend-61DAFB?style=for-the-badge&logo=react&logoColor=black" />
  <img src="https://img.shields.io/badge/TypeScript-Language-3178C6?style=for-the-badge&logo=typescript&logoColor=white" />
  <img src="https://img.shields.io/badge/PostgreSQL-Database-4169E1?style=for-the-badge&logo=postgresql&logoColor=white" />
  <img src="https://img.shields.io/badge/Ollama-Local_AI-000000?style=for-the-badge&logo=ollama&logoColor=white" />
</p>

<p align="center">
  <strong>Identify vulnerabilities. Understand threats. Strengthen security.</strong>
</p>

---

## 📌 Table of Contents

- [Overview](#-overview)
- [Key Features](#-key-features)
- [Security Tools](#-security-tools)
- [System Architecture](#-system-architecture)
- [Technology Stack](#-technology-stack)
- [Project Structure](#-project-structure)
- [Installation](#-installation)
- [Environment Configuration](#-environment-configuration)
- [Running the Application](#-running-the-application)
- [API Overview](#-api-overview)
- [Testing](#-testing)
- [Themes](#-themes)
- [Security](#-security)
- [Contributing](#-contributing)

---

## 🚀 Overview

**AEGIS** is an AI-assisted security analysis platform designed to help developers and security teams identify, understand, and manage potential security vulnerabilities.

It combines automated security scanning, vulnerability intelligence, phishing detection, AI-assisted explanations, and centralized reporting in one platform.

AEGIS aims to simplify security analysis by bringing multiple security capabilities together through a unified dashboard.

### 🎯 Project Objectives

- Automate security analysis workflows.
- Identify potential vulnerabilities in code and infrastructure.
- Provide vulnerability intelligence using CVE and EPSS information.
- Detect suspicious URLs and potential phishing threats.
- Use local AI assistance to explain findings and suggest remediation.
- Centralize security findings through reports and dashboards.

---

## ✨ Key Features

### 🔍 1. Automated Security Scanning

- Source-code security analysis.
- Infrastructure configuration scanning.
- Container image vulnerability scanning.
- Secret and credential detection.
- Web application security testing.

### 🧠 2. AI Security Assistant

Powered by **Ollama** and the Qwen2.5-Coder 1.5B model.

- AI-assisted vulnerability explanations.
- Security finding summaries.
- Remediation suggestions.
- Developer-friendly security guidance.

### 🌐 3. Vulnerability Intelligence

- CVE information.
- EPSS-based vulnerability prioritization.
- Vulnerability intelligence feeds.
- Security-related RSS information.

### 🎣 4. Phishing & URL Analysis

- Suspicious URL analysis.
- Potential phishing identification.
- URL risk assessment.
- Security awareness support.

### 📊 5. Security Dashboard

- Centralized security findings.
- Scan summaries.
- Vulnerability visibility.
- Reports and analysis.
- Organized security information.

### 🔐 6. Authentication & Role-Based Access Control

AEGIS supports role-based access with the following roles:

| Role | Access |
|---|---|
| Owner | Full platform access |
| Admin | Administrative operations |
| Analyst | Security analysis features |
| Viewer | Read-only access |

### 🎨 7. Modern User Interface

- Modern dashboard experience.
- Dark interface.
- Four accent colour palettes.
- Organized navigation.
- Security-focused visual design.

---

## 🛠️ Security Tools

AEGIS integrates multiple security tools to support different areas of security analysis.

| Tool | Purpose |
|---|---|
| <img src="https://img.shields.io/badge/Semgrep-Analysis-4B32C3?logo=semgrep&logoColor=white" /> | Static application security testing |
| <img src="https://img.shields.io/badge/Checkov-Infrastructure-5C4EE5?logo=checkov&logoColor=white" /> | Infrastructure-as-code security |
| <img src="https://img.shields.io/badge/Trivy-Scanner-1904DA?logo=aqua&logoColor=white" /> | Container and vulnerability scanning |
| <img src="https://img.shields.io/badge/Gitleaks-Secrets-EF4444?logo=git&logoColor=white" /> | Secret detection |
| <img src="https://img.shields.io/badge/OWASP_ZAP-Web_Testing-00549E?logo=owasp&logoColor=white" /> | Web application security testing |

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    A[User] --> B[React + Vite Frontend]
    B --> C[FastAPI Backend]

    C --> D[Authentication & RBAC]
    C --> E[Security Scanning]
    C --> F[Vulnerability Intelligence]
    C --> G[Phishing & URL Analysis]
    C --> H[AI Security Assistant]
    C --> I[Audit Logs & Reporting]

    E --> J[Semgrep]
    E --> K[Checkov]
    E --> L[Trivy]
    E --> M[Gitleaks]
    E --> N[OWASP ZAP]

    F --> O[CVE / EPSS / RSS]
    H --> P[Ollama]

    D --> Q[(PostgreSQL)]
    I --> Q
    F --> Q
    E --> Q
```

---

## 💻 Technology Stack

### Frontend
<p>
  <img src="https://img.shields.io/badge/React-20232A?style=flat-square&logo=react&logoColor=61DAFB" />
  <img src="https://img.shields.io/badge/Vite-646CFF?style=flat-square&logo=vite&logoColor=white" />
  <img src="https://img.shields.io/badge/TypeScript-3178C6?style=flat-square&logo=typescript&logoColor=white" />
  <img src="https://img.shields.io/badge/CSS-663399?style=flat-square&logo=css&logoColor=white" />
</p>

### Backend
<p>
  <img src="https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white" />
  <img src="https://img.shields.io/badge/SQLAlchemy-D71F00?style=flat-square&logo=sqlalchemy&logoColor=white" />
  <img src="https://img.shields.io/badge/Pydantic-E92063?style=flat-square&logo=pydantic&logoColor=white" />
</p>

### Database & Migrations
<p>
  <img src="https://img.shields.io/badge/PostgreSQL-4169E1?style=flat-square&logo=postgresql&logoColor=white" />
  <img src="https://img.shields.io/badge/Alembic-333333?style=flat-square" />
</p>

### AI & Security
<p>
  <img src="https://img.shields.io/badge/Ollama-000000?style=flat-square&logo=ollama&logoColor=white" />
  <img src="https://img.shields.io/badge/Semgrep-4B32C3?style=flat-square" />
  <img src="https://img.shields.io/badge/Trivy-1904DA?style=flat-square" />
  <img src="https://img.shields.io/badge/Gitleaks-EF4444?style=flat-square" />
  <img src="https://img.shields.io/badge/OWASP_ZAP-00549E?style=flat-square" />
</p>

### Testing
<p>
  <img src="https://img.shields.io/badge/Pytest-0A9EDC?style=flat-square&logo=pytest&logoColor=white" />
</p>

---

## 📁 Project Structure

```text
AEGIS/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   └── main.py
│   │
│   ├── tests/
│   ├── alembic/
│   ├── requirements.txt
│   └── dev_db.sh
│
├── frontend/
│   ├── src/
│   ├── public/
│   ├── package.json
│   └── vite.config.ts
│
├── README.md
└── .gitignore
```

*The structure above is a high-level representation. Adjust it to match the actual repository folders.*

---

## ⚙️ Installation

### 1. Clone the Repository

```bash
git clone https://github.com/HARSHA-TKD/AEGIS.git
cd AEGIS
```

### 2. Backend Setup

```bash
cd backend

python -m venv venv
```

Activate the virtual environment.

**Linux / macOS:**

```bash
source venv/bin/activate
```

**Windows:**

```powershell
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### 3. Database Setup

Run the database development script if it is included in your repository:

```bash
bash dev_db.sh
```

Apply database migrations:

```bash
alembic upgrade head
```

### 4. Frontend Setup

Open another terminal:

```bash
cd frontend
npm install
```

---

## 🔧 Environment Configuration

Create the required environment files using the configuration expected by your application.

### Backend `.env`

```env
APP_NAME=AEGIS
ENVIRONMENT=development
API_PREFIX=/api

DATABASE_URL=postgresql://user:password@localhost:5432/aegis

AI_ENABLED=true
AI_PROVIDER=ollama
AI_MODEL=qwen2.5-coder:1.5b

SCHEDULER_ENABLED=true
```

### Frontend `.env`

```env
VITE_API_URL=http://localhost:8000
```

**Important:** Replace example credentials and database values with your own local configuration. Never commit real passwords, API keys, or secrets to GitHub.

---

## ▶️ Running the Application

### Start the Backend

From the backend directory:

```bash
uvicorn app.main:app --reload
```

Backend API:

```text
http://localhost:8000
```

API documentation:

```text
http://localhost:8000/docs
```

### Start the Frontend

From the frontend directory:

```bash
npm run dev
```

Open the local development URL displayed in your terminal.

---

## 🔌 API Overview

The following table describes the main API areas.

| API Area | Purpose |
|---|---|
| Authentication | Login and user authentication |
| Users | User and role management |
| Scanning | Security scan operations |
| Vulnerability Intelligence | CVE and EPSS information |
| Phishing Analysis | Suspicious URL analysis |
| AI Assistant | AI-assisted security guidance |
| Reports | Security reporting |
| Audit Logs | Activity tracking |

Refer to the FastAPI documentation at `/docs` for the available routes and request schemas.

---

## 🧪 Testing

Run backend tests using:

```bash
pytest
```

Run frontend checks using the scripts configured in `package.json`.

---

## 🎨 Themes

AEGIS provides a dark interface with four accent colour palettes to support a consistent and customizable dashboard experience.

---

## 🔐 Security

AEGIS is intended to support authorized security analysis and defensive security workflows.

- Only scan systems and applications you own or have permission to test.
- Store credentials and secrets securely.
- Do not expose sensitive configuration files.
- Review AI-generated recommendations before applying them.
- Keep security tools and dependencies updated.

---

## 🤝 Contributing

Contributions, suggestions, and improvements are welcome.

1. Fork the repository.
2. Create a feature branch.
3. Make your changes.
4. Test your changes.
5. Submit a pull request with a clear description.

---

<p align="center">
  <strong>AEGIS — Build Secure. Think Ahead. Stay Protected.</strong>
</p>

<p align="center">
  Developed with a focus on AI-assisted cybersecurity and modern security engineering.
</p>

