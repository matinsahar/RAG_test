"""Document management API endpoints"""

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from sqlalchemy import text
from pathlib import Path
import shutil
from typing import List
from loguru import logger

from app.database import get_db
from app.models import DocumentUploadResponse, DocumentInfo, DocumentListResponse
from app.rag.document_processor import document_processor
from app.config import settings

router = APIRouter(prefix="/api/documents", tags=["Documents"])

# Ensure upload directory exists
UPLOAD_DIR = Path(settings.UPLOAD_DIR)
UPLOAD_DIR.mkdir(exist_ok=True)


@router.post("/upload", response_model=DocumentUploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Upload a PDF document for RAG processing.

    The document will be:
    1. Saved to the upload directory
    2. Text extracted from PDF
    3. Split into chunks
    4. Embedded using OpenAI
    5. Stored in vector database

    Supports Persian text in PDFs.
    """
    try:
        # Validate file extension
        file_ext = Path(file.filename).suffix.lower()
        if file_ext not in settings.ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid file type. Allowed: {settings.ALLOWED_EXTENSIONS}"
            )

        # Check file size
        file.file.seek(0, 2)  # Seek to end
        file_size = file.file.tell()
        file.file.seek(0)  # Reset to beginning

        if file_size > settings.MAX_FILE_SIZE:
            raise HTTPException(
                status_code=400,
                detail=f"File too large. Max size: {settings.MAX_FILE_SIZE / 1024 / 1024}MB"
            )

        # Save file
        file_path = UPLOAD_DIR / file.filename
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        logger.info(f"Saved file: {file.filename} ({file_size} bytes)")

        # Process document
        result = document_processor.process_and_store_document(
            db=db,
            file_path=str(file_path),
            filename=file.filename,
            file_size=file_size
        )

        return DocumentUploadResponse(
            document_id=result["document_id"],
            filename=result["filename"],
            file_size=file_size,
            status="processed",
            message=f"سند با موفقیت پردازش شد. {result['chunks']} بخش ایجاد شد."
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error uploading document: {e}")
        raise HTTPException(status_code=500, detail=f"خطا در آپلود سند: {str(e)}")


@router.get("", response_model=DocumentListResponse)
async def list_documents(db: Session = Depends(get_db)):
    """
    Get list of all uploaded documents.

    Returns document metadata including:
    - filename
    - upload date
    - processing status
    - number of chunks
    """
    try:
        results = db.execute(
            text("""
                SELECT id, document_id, filename, file_size, upload_date, processed, chunk_count
                FROM documents
                ORDER BY upload_date DESC
            """)
        ).fetchall()

        documents = [
            DocumentInfo(
                id=row[0],
                document_id=row[1],
                filename=row[2],
                file_size=row[3],
                upload_date=row[4],
                processed=row[5],
                chunk_count=row[6]
            )
            for row in results
        ]

        return DocumentListResponse(documents=documents, total=len(documents))

    except Exception as e:
        logger.error(f"Error listing documents: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{document_id}")
async def delete_document(
    document_id: str,
    db: Session = Depends(get_db)
):
    """
    Delete a document and all its embeddings.

    This will:
    1. Delete all chunk embeddings
    2. Delete document metadata
    3. Remove the physical file (optional)
    """
    try:
        # Check if document exists
        result = db.execute(
            text("SELECT file_path FROM documents WHERE document_id = :doc_id"),
            {"doc_id": document_id}
        ).fetchone()

        if not result:
            raise HTTPException(status_code=404, detail="Document not found")

        file_path = result[0]

        # Delete embeddings
        db.execute(
            text("DELETE FROM document_embeddings WHERE document_id = :doc_id"),
            {"doc_id": document_id}
        )

        # Delete document record
        db.execute(
            text("DELETE FROM documents WHERE document_id = :doc_id"),
            {"doc_id": document_id}
        )

        db.commit()

        # Delete physical file
        try:
            Path(file_path).unlink(missing_ok=True)
            logger.info(f"Deleted file: {file_path}")
        except Exception as e:
            logger.warning(f"Could not delete file {file_path}: {e}")

        logger.info(f"Deleted document: {document_id}")

        return {"message": f"Document {document_id} deleted successfully"}

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting document: {e}")
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{document_id}")
async def get_document_info(
    document_id: str,
    db: Session = Depends(get_db)
):
    """
    Get detailed information about a specific document.
    """
    try:
        result = db.execute(
            text("""
                SELECT id, document_id, filename, file_size, upload_date,
                       processed, chunk_count, metadata
                FROM documents
                WHERE document_id = :doc_id
            """),
            {"doc_id": document_id}
        ).fetchone()

        if not result:
            raise HTTPException(status_code=404, detail="Document not found")

        return {
            "id": result[0],
            "document_id": result[1],
            "filename": result[2],
            "file_size": result[3],
            "upload_date": result[4],
            "processed": result[5],
            "chunk_count": result[6],
            "metadata": result[7]
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting document info: {e}")
        raise HTTPException(status_code=500, detail=str(e))
