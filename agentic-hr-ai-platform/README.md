# 🤖 Agentic AI-Powered HR Automation Platform

An intelligent HR automation platform that uses AI agents and NLP to autonomously manage HR workflows including employee onboarding, leave management, and HR query resolution.

---

## 📁 Project Structure

```
agentic-hr-ai-platform/
├── frontend/               # React.js frontend
├── backend/                # FastAPI backend
├── ai_layer/               # LLM engine & agent controller
├── data/                   # HR policies, employee data, knowledge base
├── workflows/              # Workflow automation scripts
├── tests/                  # Unit & integration tests
├── docker/                 # Docker configuration
└── docs/                   # Documentation
```

---

## 🚀 Quick Start

### Prerequisites
- Node.js >= 18
- Python >= 3.10
- PostgreSQL
- Anthropic API Key

### 1. Clone & Setup

```bash
git clone https://github.com/yourorg/agentic-hr-ai-platform.git
cd agentic-hr-ai-platform
```

### 2. Configure Environment

```bash
cp .env.example .env
# Fill in your API keys and DB credentials
```

### 3. Run the Project

```bash
chmod +x run_project.sh
./run_project.sh
```

---

## ⚙️ Manual Setup

### Backend

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm start
```

---

## 🔑 Key Features

| Feature | Description |
|---|---|
| 🤖 AI HR Chatbot | Natural language HR query resolution |
| 📋 Onboarding | Automated new employee onboarding |
| 🏖️ Leave Management | AI-driven leave request processing |
| 📚 Policy Knowledge Base | Instant HR policy answers |
| 🔄 Workflow Automation | Multi-step HR workflow orchestration |
| 👤 Human-in-the-Loop | Approval gates for sensitive operations |

---

## 🧑‍💻 Tech Stack

- **Frontend**: React.js, Tailwind CSS
- **Backend**: Python, FastAPI
- **AI Layer**: Claude API (Anthropic), LangChain
- **Database**: PostgreSQL
- **Auth**: JWT
- **Email**: SMTP / SendGrid

---

## 📡 API Endpoints

See [`docs/api_documentation.md`](docs/api_documentation.md) for full API reference.

---

## 🧪 Tests

```bash
cd tests
pytest test_chatbot.py test_leave_flow.py test_onboarding.py -v
```

---

## 📄 License

MIT License — see LICENSE for details.
