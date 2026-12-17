from backend.app.database_routes import router as database_router
from fastapi import FastAPI
from pydantic import BaseModel, Field

from backend.app.rag_retrieval import search_knowledge
from backend.agent.agent_runner import ask_adk_agent

app = FastAPI(
    title="Hospital Voice AI",
    description="AI-powered hospital voice assistant",
    version="1.0.0"
)
app.include_router(database_router)

class SearchRequest(BaseModel):
    query: str = Field(min_length=3, max_length=500)


class ChatRequest(BaseModel):
    message: str = Field(min_length=2, max_length=1000)
    session_id: str | None = None


@app.get("/")
def home():
    return {"message": "Hospital Voice AI is running"}


@app.get("/health")
def health():
    return {"status": "healthy", "service": "hospital-voice-ai"}


@app.post("/knowledge/search")
def knowledge_search(request: SearchRequest):
    results = search_knowledge(request.query)

    return {
        "query": request.query,
        "results": results,
        "result_count": len(results)
    }


@app.post("/chat")
async def chat(request: ChatRequest):
    result = await ask_adk_agent(
        message=request.message,
        session_id=request.session_id
    )

    return {
        "question": request.message,
        "answer": result["answer"],
        "session_id": result["session_id"]
    }