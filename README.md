# Hospital Voice AI

An AI-powered hospital voice assistant for patient enquiries, department guidance, doctor availability and appointment assistance.

## Project Status
Phase 1 - Backend Foundation

## Technology Stack
- Python
- FastAPI
- Uvicorn

## Backend Setup

### Create virtual environment
python -m venv venv

### Activate (Windows PowerShell)
venv\Scripts\Activate.ps1

### Install dependencies
pip install fastapi "uvicorn[standard]" python-dotenv pydantic-settings

### Run backend
python -m uvicorn backend.app.main:app --reload

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | / | Welcome message |
| GET | /health | Health check |
| GET | /docs | API documentation |

## Local Server
http://127.0.0.1:8000

## Project Structure
- backend/ - Backend application
- frontend/ - Admin dashboard
- docs/ - Project documentation
- .env.example - Environment configuration template

## Upcoming Phases
1. Hospital Knowledge Base and RAG
2. AI Agent Integration
3. Doctor Schedules and Appointment Management
4. Voice Processing
5. Telephony Integration
6. Admin Dashboard and Analytics

## Safety
This assistant provides administrative hospital information. It does not diagnose medical conditions or prescribe treatment. Emergency cases must be escalated to appropriate human assistance.

