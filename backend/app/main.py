from fastapi import FastAPI

app = FastAPI(
    title="Hospital Voice AI",
    description="AI-powered hospital voice assistant",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "Hospital Voice AI Backend is running!"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "hospital-voice-ai"
    }
