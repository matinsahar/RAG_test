"""Chat API endpoints"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import List
from loguru import logger

from app.database import get_db
from app.models import ChatRequest, ChatResponse, SessionInfo, SessionListResponse
from app.agents.chatbot import chatbot

router = APIRouter(prefix="/api/chat", tags=["Chat"])


@router.post("", response_model=ChatResponse)
async def chat_endpoint(
    request: ChatRequest,
    db: Session = Depends(get_db)
):
    """
    Send a message to the chatbot and get a response.

    The chatbot will:
    - Search relevant documents using RAG
    - Use database tools if needed
    - Maintain conversation history
    - Respond in Persian

    Example:
    ```
    POST /api/chat
    {
        "message": "چند عکس کوکاکولا موجود است؟",
        "session_id": "user123"
    }
    ```
    """
    try:
        result = chatbot.chat(
            db=db,
            user_message=request.message,
            session_id=request.session_id
        )

        return ChatResponse(**result)

    except Exception as e:
        logger.error(f"Error in chat endpoint: {e}")
        raise HTTPException(status_code=500, detail=f"خطا در پردازش پیام: {str(e)}")


@router.get("/sessions", response_model=SessionListResponse)
async def list_sessions(db: Session = Depends(get_db)):
    """
    Get list of all chat sessions.

    Returns:
    - List of active sessions with metadata
    """
    try:
        results = db.execute(
            text("""
                SELECT session_id, created_at, updated_at, message_count
                FROM chat_sessions
                ORDER BY updated_at DESC
            """)
        ).fetchall()

        sessions = [
            SessionInfo(
                session_id=row[0],
                created_at=row[1],
                updated_at=row[2],
                message_count=row[3]
            )
            for row in results
        ]

        return SessionListResponse(sessions=sessions, total=len(sessions))

    except Exception as e:
        logger.error(f"Error listing sessions: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/sessions/{session_id}")
async def clear_session(
    session_id: str,
    db: Session = Depends(get_db)
):
    """
    Clear conversation history for a specific session.

    This deletes all messages but keeps the session record.
    """
    try:
        # Check if session exists
        result = db.execute(
            text("SELECT id FROM chat_sessions WHERE session_id = :sid"),
            {"sid": session_id}
        ).fetchone()

        if not result:
            raise HTTPException(status_code=404, detail="Session not found")

        # Delete conversation history
        db.execute(
            text("DELETE FROM conversation_history WHERE session_id = :sid"),
            {"sid": session_id}
        )

        # Reset message count
        db.execute(
            text("""
                UPDATE chat_sessions
                SET message_count = 0, updated_at = CURRENT_TIMESTAMP
                WHERE session_id = :sid
            """),
            {"sid": session_id}
        )

        db.commit()

        logger.info(f"Cleared session: {session_id}")

        return {"message": f"Session {session_id} cleared successfully"}

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error clearing session: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/sessions/{session_id}/history")
async def get_session_history(
    session_id: str,
    db: Session = Depends(get_db)
):
    """
    Get conversation history for a specific session.
    """
    try:
        results = db.execute(
            text("""
                SELECT role, content, timestamp
                FROM conversation_history
                WHERE session_id = :sid
                ORDER BY timestamp ASC
            """),
            {"sid": session_id}
        ).fetchall()

        history = [
            {
                "role": row[0],
                "content": row[1],
                "timestamp": row[2]
            }
            for row in results
        ]

        return {
            "session_id": session_id,
            "message_count": len(history),
            "history": history
        }

    except Exception as e:
        logger.error(f"Error getting session history: {e}")
        raise HTTPException(status_code=500, detail=str(e))
