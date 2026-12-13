from fastapi import FastAPI
from pydantic import BaseModel, Field
from backend.app.rag_retrieval import search_knowledge

app = FastAPI(
    title="Hospital Voice AI",
    description="AI-powered hospital voice assistant",
    version="1.0.0"
)


class SearchRequest(BaseModel):
    query: str = Field(min_length=3, max_length=500)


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
