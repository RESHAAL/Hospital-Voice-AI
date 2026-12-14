from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from backend.agent.adk_agent import root_agent
from backend.agent.config import GROQ_API_KEY
from backend.app.rag_retrieval import search_knowledge

APP_NAME = "hospital_voice_ai"
USER_ID = "hospital_caller"

session_service = InMemorySessionService()

runner = Runner(
    agent=root_agent,
    app_name=APP_NAME,
    session_service=session_service
)


async def ask_adk_agent(message: str, session_id: str = None):
    if not GROQ_API_KEY:
        raise ValueError("GROQ_API_KEY is not configured.")

    if session_id is None:
        session = await session_service.create_session(
            app_name=APP_NAME,
            user_id=USER_ID
        )
        session_id = session.id

    results = search_knowledge(message, n_results=3)

    context = "\n\n".join(
        item["content"] for item in results
    )

    full_message = (
        f"Hospital knowledge base context:\n{context}\n\n"
        f"Caller question: {message}\n\n"
        "Return only the final answer. Do not reveal internal reasoning."
    )

    content = types.Content(
        role="user",
        parts=[types.Part(text=full_message)]
    )

    response_text = ""

    async for event in runner.run_async(
        user_id=USER_ID,
        session_id=session_id,
        new_message=content
    ):
        if event.is_final_response() and event.content:
            if event.content.parts:
                response_text = "".join(
                    part.text
                    for part in event.content.parts
                    if part.text and not getattr(part, "thought", False)
                )

    return {
        "answer": response_text.strip(),
        "session_id": session_id
    }