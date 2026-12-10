AEGIS — Secure Code Review Platform
AEGIS is a full-featured secure code review and vulnerability management platform that integrates real security scanners, RBAC-controlled audit access, AI-assisted remediation guidance, phishing/URL analysis, and daily cybersecurity news feeds.
📋 Table of Contents
- Features (#-features)
- 🏗️ Architecture (#architecture)
- 📦 Installation (#-installation)
- 🔧 Configuration (#-configuration)
- 🚀 Usage (#-usage)
- 🔌 API Endpoints (#-api-endpoints)
- 🧪 Testing (#-testing)
- 🌙 Dark Mode (#-dark-mode)
- 📁 Project Structure (#-project-structure)
- 🤝 Contributing (#-contributing)
- 📄 License (#-license)
✨ Features
Security Scanning
- Multi-engine scanning: Semgrep, Checkov, Trivy, Gitleaks, OWASP ZAP
- Real-time vulnerability detection with risk scoring
- Sequential and parallel scanner execution
- Source code and GitHub repository scanning
Vulnerability Alerts
- CVE/EPSS tracking with severity filtering
- Daily cybersecurity news feed via RSS aggregation
- Exploited vulnerability highlighting
Phishing Identifier
- Email and URL analysis with heuristic detection
- Indicators extraction (URLs, emails, suspicious patterns)
- Risk scoring with verdict categories
- AI-powered analysis for subtle indicators
AI Assistant
- Local AI via Ollama (qwen2.5-coder:1.5b)
- Fix guidance and remediation recommendations
- Context-aware responses using workspace snapshot
Reports & Dashboard
- Interactive dashboard with security posture metrics
- Report generation and scheduling
- Scan history and project security views
Authentication & Access Control
- JWT-based authentication
- RBAC (owner, admin, analyst, viewer)
- Admin vault with base64 code gate
- Admin audit log
UI/UX
- Dark mode with 4 accent palettes (orange, blue, graphite, teal)
- Responsive design
- Modern React + Vite frontend
🏗️ Architecture
AEGIS_ORG/
├── backend/                 # FastAPI application
│   ├── app/
│   │   ├── api/             # API routes
│   │   ├── core/            # Config, security, dependencies
│   │   ├── db/              # Database base
│   │   ├── models/          # SQLAlchemy models
│   │   ├── schemas/         # Pydantic schemas
│   │   └── services/        # Business logic
│   ├── alembic/             # Database migrations
│   ├── scripts/             # Dev DB scripts
│   ├── .env                 # Environment variables (local only)
│   └── requirements.txt     # Python dependencies
├── database/                # Mirror of backend models
│   ├── alembic/             # DB migrations
│   ├── db/                  # Database base
│   └── models/              # DB models
├── frontend/                # React + Vite frontend
│   ├── src/
│   │   ├── components/      # Reusable UI components
│   │   ├── lib/             # API, auth, theme libraries
│   │   ├── pages/           # Page components
│   │   ├── data/            # Static data
│   │   └── styles/          # CSS styles
│   ├── .env                 # Environment variables (local only)
│   └── vite.config.ts       # Build configuration
├── scripts/                 # Browser smoke tests
├── .gitignore               # Git ignore rules
└── README.md                # This file
📦 Installation
Prerequisites
- Python 3.11+
- Node.js 18+ (npm or pnpm)
- PostgreSQL 15+
- Ollama (for AI assistant) — optional
Backend Setup
cd /home/harsha/AEGIS_ORG/backend

# Create virtual environment
python -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Set up database
./scripts/dev_db.sh start

# Run migrations
alembic upgrade head

# Configure environment
cp .env.example .env
# Edit .env with your settings
Frontend Setup
cd /home/harsha/AEGIS_ORG/frontend

# Install dependencies
npm install

# Configure environment
cp .env.example .env
# Edit .env with VITE_API_URL=http://127.0.0.1:8000
🔧 Configuration
Environment Variables
Create .env files in both backend/ and frontend/ directories:
Backend .env:
ADMIN_VAULT_CODE=your_base64_encoded_code
ADMIN_ACCENT_KEY=your_secret_key
API_PREFIX=/api
APP_NAME=Aegis API
ENVIRONMENT=development
DATABASE_URL=postgresql+psycopg://user:password@localhost:5432/aegis
ENABLE_SCHEDULER=true
AI_ENABLED=true
AI_PROVIDER=ollama
AI_BASE_URL=http://127.0.0.1:11434
AI_MODEL=qwen2.5-coder:1.5b
AI_TIMEOUT_SECONDS=120
AI_TEMPERATURE=0.3
Frontend .env:
VITE_API_URL=http://127.0.0.1:8000
Note: Never commit .env files to version control. They are excluded via .gitignore.
🚀 Usage
Start Backend
cd /home/harsha/AEGIS_ORG/backend
source .venv/bin/activate
export PATH="/home/harsha/.local/bin:/home/harsha/.local/usr/bin:$PATH"
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
Start Frontend
cd /home/harsha/AEGIS_ORG/frontend
npm run dev
# or
./node_modules/.bin/vite --host 0.0.0.0 --port 5173
Access the Application
- Frontend: http://localhost:5173/
- API: http://127.0.0.1:8000/health
- API Docs: http://127.0.0.1:8000/docs
🔌 API Endpoints
Endpoint
/health
/api/auth/login
/api/auth/register
/api/scanners
/api/scans/target
/api/intel
/api/intel/sync
/api/intel/news
/api/intel/news/sync
/api/phishing/analyze
/api/audit
/api/audit/verify
/api/assistant/chat
/api/assistant/status
🧪 Testing
Backend Tests
cd /home/harsha/AEGIS_ORG/backend
source .venv/bin/activate
export PATH="/home/harsha/.local/bin:/home/harsha/.local/usr/bin:$PATH"
pytest -q
Frontend Build
cd /home/harsha/AEGIS_ORG/frontend
./node_modules/.bin/tsc --noEmit
./node_modules/.bin/vite build
Browser Smoke Tests
cd /home/harsha/AEGIS_ORG
python3 scripts/browser_smoke.py
🌙 Dark Mode
AEGIS includes a dark theme with 4 accent palettes:
- Orange (default)
- Blue
- Graphite
- Teal
Toggle theme in Settings page.
📁 Project Structure
AEGIS_ORG/
├── backend/                 # FastAPI backend
│   ├── app/
│   ├── alembic/
│   ├── scripts/
│   ├── seed/
│   ├── tests/
│   └── requirements.txt
├── database/                # Database models and migrations
├── frontend/                # React + Vite frontend
│   ├── src/
│   ├── package.json
│   └── vite.config.ts
├── scripts/                 # Utility scripts
├── .gitignore               # Git ignore rules
└── README.md                # This file
🤝 Contributing
1. Fork the repository
2. Create a feature branch (git checkout -b feature/your-feature)
3. Make your changes
4. Run tests (pytest and vite build)
5. Commit your changes (git commit -m 'Add feature')
6. Push to the branch (git push origin feature/your-feature)
7. Open a Pull Request
📄 License
This project is licensed under the MIT License.
🔒 Security
If you discover a security vulnerability, please do not disclose it publicly. Instead, please report it responsibly.
AEGIS — Secure Code Review Platform 🛡️
