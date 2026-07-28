from fastapi import APIRouter

from app.schemas.chat import ChatRequest, ChatResponse
from app.services.ai_agent import ai_agent

router = APIRouter(prefix="/api/chat", tags=["ai-chat"])


@router.post("/", response_model=ChatResponse)
async def chat_with_agent(request: ChatRequest):
    result = await ai_agent.chat(request.message, request.context)
    return ChatResponse(
        response=result["response"],
        suggestions=result.get("suggestions"),
    )
