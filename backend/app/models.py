"""Pydantic models for API requests and responses"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


# Chat Models
class ChatRequest(BaseModel):
    """Request model for chat endpoint"""
    message: str = Field(..., min_length=1, description="User message in Persian or English")
    session_id: str = Field(..., min_length=1, description="Unique session identifier")

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "message": "چند عکس کوکاکولا موجود است؟",
                    "session_id": "user123"
                }
            ]
        }
    }


class ChatResponse(BaseModel):
    """Response model for chat endpoint"""
    response: str = Field(..., description="Chatbot response")
    session_id: str
    sources: Optional[List[Dict[str, Any]]] = Field(default=None, description="Source documents used")
    timestamp: datetime = Field(default_factory=datetime.utcnow)

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "response": "طبق بررسی موجودی، 3 عدد کوکاکولا در انبار A موجود است.",
                    "session_id": "user123",
                    "sources": [
                        {"document": "inventory.pdf", "relevance": 0.95}
                    ],
                    "timestamp": "2024-01-15T10:30:00"
                }
            ]
        }
    }


# Document Models
class DocumentUploadResponse(BaseModel):
    """Response model for document upload"""
    document_id: str
    filename: str
    file_size: int
    status: str
    message: str


class DocumentInfo(BaseModel):
    """Document information model"""
    id: int
    document_id: str
    filename: str
    file_size: int
    upload_date: datetime
    processed: bool
    chunk_count: int


class DocumentListResponse(BaseModel):
    """Response model for listing documents"""
    documents: List[DocumentInfo]
    total: int


# Session Models
class SessionInfo(BaseModel):
    """Chat session information"""
    session_id: str
    created_at: datetime
    updated_at: datetime
    message_count: int


class SessionListResponse(BaseModel):
    """Response model for listing sessions"""
    sessions: List[SessionInfo]
    total: int


# Health Check
class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    app_name: str
    version: str
    database_connected: bool
    pgvector_enabled: bool
