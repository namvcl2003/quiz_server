from fastapi import APIRouter, HTTPException
from models.chat_models import ChatRequest, ChatResponse
from services.groq_chat import bot

router = APIRouter()

@router.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    try:
        return await bot.chat(req.message, req.user_id, req.temperature)
    except Exception as e:
        raise HTTPException(500, f"Chatbot error: {e}")

@router.on_event("startup")
async def startup_event():
    await bot.init()