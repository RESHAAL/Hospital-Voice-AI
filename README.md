# Hospital Voice AI 🏥

An AI-powered hospital voice assistant designed to handle patient enquiries, provide department guidance, retrieve hospital information, and support doctor availability and appointment management.

The project combines **FastAPI, Google ADK, Groq LLM, and Retrieval-Augmented Generation (RAG)** to build an intelligent hospital receptionist.

## 🚀 Project Status

**Overall Progress: 43%**

| Phase | Description | Status |
|---|---|---|
| Phase 1 | Backend Foundation | ✅ Completed |
| Phase 2 | Hospital Knowledge Base & RAG | ✅ Completed |
| Phase 3 | AI Agent Integration | ✅ Completed |
| Phase 4 | Doctor Schedules & Appointment Management | 🔄 In Progress |
| Phase 5 | Voice Processing | ⏳ Upcoming |
| Phase 6 | Telephony Integration | ⏳ Upcoming |
| Phase 7 | Admin Dashboard, Analytics & Deployment | ⏳ Upcoming |

## 🛠️ Technology Stack

### Backend
- Python
- FastAPI
- Uvicorn

### AI & Agent
- Google Agent Development Kit (ADK)
- Groq API
- GPT-OSS-120B
- LiteLLM

### Knowledge Retrieval
- ChromaDB
- Sentence Transformers
- all-MiniLM-L6-v2
- Retrieval-Augmented Generation (RAG)

### Configuration
- Python Dotenv
- Environment variables

### Planned Technologies
- PostgreSQL
- Twilio Voice API
- Deepgram Speech-to-Text
- Text-to-Speech
- Next.js and TypeScript
- Langfuse Analytics
- Docker

## 🧠 Implemented Features

### 1. Backend Foundation
- FastAPI application setup.
- Health-check endpoint.
- API documentation through Swagger UI.

### 2. Hospital Knowledge Base
- Structured Markdown-based hospital information.
- Hospital details, departments, doctors and FAQs.
- Document ingestion and text chunking.
- Vector embeddings using Sentence Transformers.
- Persistent ChromaDB vector storage.

### 3. RAG Integration
- Semantic search over hospital documents.
- Context retrieval for patient queries.
- Knowledge retrieval API endpoint.

### 4. AI Agent Integration
- Google ADK-based hospital receptionist agent.
- Groq LLM integration through LiteLLM.
- RAG-powered responses.
- Conversation context retention using in-memory sessions.
- Department and hospital information assistance.

### 5. Safety Controls
- No medical diagnosis or prescriptions.
- Emergency-related queries receive emergency-care guidance.
- No invented doctor schedules or hospital information.
- Unknown information is handled transparently.

## 📡 API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Welcome message |
| GET | `/health` | Backend health check |
| POST | `/knowledge/search` | Search hospital knowledge base |
| POST | `/chat` | Interact with AI receptionist |
| GET | `/docs` | Swagger API documentation |

## 💻 Project Setup

### 1. Clone Repository

```bash
git clone https://github.com/RESHAAL/Hospital-Voice-AI.git
cd Hospital-Voice-AI
```

### 2. Create Virtual Environment

```powershell
python -m venv venv
```

### 3. Install Dependencies

```powershell
.\venv\Scripts\python.exe -m pip install -r backend/requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root using `.env.example` as a template.

Configure your Groq API key:

```env
GROQ_API_KEY=your_groq_api_key
```

Do not commit your `.env` file or expose API keys.

### 5. Run Backend

```powershell
.\venv\Scripts\python.exe -m uvicorn backend.app.main:app --reload
```

### 6. Access Application

- Backend: http://127.0.0.1:8000
- Swagger Documentation: http://127.0.0.1:8000/docs
- Health Check: http://127.0.0.1:8000/health

## 📁 Project Structure

```text
Hospital-Voice-AI/
│
├── backend/
│   ├── agent/
│   │   ├── __init__.py
│   │   ├── adk_agent.py
│   │   ├── agent_runner.py
│   │   └── config.py
│   │
│   ├── app/
│   │   ├── main.py
│   │   ├── rag_ingestion.py
│   │   └── rag_retrieval.py
│   │
│   ├── database/
│   │   └── __init__.py
│   │
│   ├── knowledge_base/
│   │   ├── hospital/
│   │   ├── departments/
│   │   ├── doctors/
│   │   └── faqs/
│   │
│   ├── requirements.txt
│   └── chroma_db/
│
├── tests/
│   └── test_agent_safety.py
│
├── .env.example
├── .gitignore
└── README.md
```

*Note: The database module is currently being developed. PostgreSQL integration is planned.*

## 🔄 Current Development: Phase 4

**Doctor Schedules & Appointment Management**

Planned implementation:
- Database configuration.
- Doctor and department records.
- Doctor availability and schedule management.
- Appointment booking and cancellation.
- Appointment validation.
- Database-backed appointment confirmation.

## 🔮 Upcoming Development

### Phase 5 — Voice Processing
- Speech-to-Text integration.
- Text-to-Speech integration.
- Natural voice interaction.
- Conversation interruption handling.

### Phase 6 — Telephony Integration
- Twilio integration.
- Incoming and outgoing calls.
- Real-time voice streaming.

### Phase 7 — Admin Dashboard & Deployment
- Hospital information management.
- Doctor and schedule management.
- Call analytics and monitoring.
- LLM token and API cost tracking.
- Deployment and final integration.

## 🔐 Safety & Privacy

- The assistant is an administrative information system, not a medical professional.
- It does not diagnose conditions or prescribe medication.
- Emergency cases must be directed to appropriate medical assistance.
- Appointment confirmations must only be issued after successful database transactions.
- Patient information must be handled securely.

## 👩‍💻 Repository

**GitHub:** https://github.com/RESHAAL/Hospital-Voice-AI

**Current branch:** `main`
