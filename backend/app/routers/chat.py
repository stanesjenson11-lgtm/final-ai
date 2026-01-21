"""
Chat router - website chatbot integration
"""

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from typing import Optional
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/chat", tags=["chat"])


class ChatMessage(BaseModel):
    message: str
    conversation_id: Optional[str] = None


class ChatResponse(BaseModel):
    response: str
    conversation_id: str
    model: str


@router.post("/", response_model=ChatResponse)
async def chat(
    req: ChatMessage,
    public_key: str = Query(...),
):
    """
    Public chat endpoint for website embedding
    Identified by public_key instead of authentication
    """
    
    # TODO: Implement chat execution
    # 1. Look up agent by public_key
    # 2. Execute agent with message
    # 3. Return response
    
    return {
        "response": "I'm an AI agent. How can I help?",
        "conversation_id": req.conversation_id or "new",
        "model": "mistral-7b",
    }


@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "ok"}
