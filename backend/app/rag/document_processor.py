"""Document processing for RAG - PDF parsing and chunking"""

from typing import List, Dict, Any
from pathlib import Path
import uuid
from pypdf import PdfReader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from sqlalchemy.orm import Session
from sqlalchemy import text
from loguru import logger

from app.config import settings
from app.rag.embeddings import embedding_service


class DocumentProcessor:
    """Handles document processing, chunking, and storage"""

    def __init__(self):
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.CHUNK_SIZE,
            chunk_overlap=settings.CHUNK_OVERLAP,
            length_function=len,
            separators=["\n\n", "\n", ". ", " ", ""]
        )

    def extract_text_from_pdf(self, file_path: str) -> str:
        """
        Extract text from PDF file (supports Persian text).

        Args:
            file_path: Path to PDF file

        Returns:
            Extracted text content
        """
        try:
            reader = PdfReader(file_path)
            text_parts = []

            for page_num, page in enumerate(reader.pages):
                text = page.extract_text()
                if text:
                    text_parts.append(text)
                    logger.debug(f"Extracted text from page {page_num + 1}")

            full_text = "\n\n".join(text_parts)
            logger.info(f"Extracted {len(full_text)} characters from {len(reader.pages)} pages")
            return full_text

        except Exception as e:
            logger.error(f"Error extracting text from PDF: {e}")
            raise

    def chunk_text(self, text: str) -> List[str]:
        """
        Split text into chunks.

        Args:
            text: Text to split

        Returns:
            List of text chunks
        """
        try:
            chunks = self.text_splitter.split_text(text)
            logger.info(f"Split text into {len(chunks)} chunks")
            return chunks

        except Exception as e:
            logger.error(f"Error chunking text: {e}")
            raise

    def process_and_store_document(
        self,
        db: Session,
        file_path: str,
        filename: str,
        file_size: int
    ) -> Dict[str, Any]:
        """
        Process a document and store it with embeddings in the database.

        Args:
            db: Database session
            file_path: Path to the document file
            filename: Original filename
            file_size: File size in bytes

        Returns:
            Dictionary with processing results
        """
        try:
            # Generate unique document ID
            document_id = str(uuid.uuid4())

            # Store document metadata
            db.execute(
                text("""
                    INSERT INTO documents
                    (document_id, filename, file_path, file_size, processed, chunk_count)
                    VALUES (:doc_id, :filename, :filepath, :filesize, FALSE, 0)
                """),
                {
                    "doc_id": document_id,
                    "filename": filename,
                    "filepath": file_path,
                    "filesize": file_size
                }
            )
            db.commit()

            # Extract text from PDF
            logger.info(f"Processing document: {filename}")
            text = self.extract_text_from_pdf(file_path)

            if not text.strip():
                raise ValueError("No text content extracted from PDF")

            # Chunk the text
            chunks = self.chunk_text(text)

            if not chunks:
                raise ValueError("No chunks generated from text")

            # Generate embeddings for all chunks
            logger.info(f"Generating embeddings for {len(chunks)} chunks...")
            embeddings = embedding_service.generate_embeddings_batch(chunks)

            # Store chunks with embeddings
            for idx, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
                db.execute(
                    text("""
                        INSERT INTO document_embeddings
                        (document_id, document_name, chunk_text, chunk_index, embedding)
                        VALUES (:doc_id, :doc_name, :chunk_text, :chunk_idx, :embedding)
                    """),
                    {
                        "doc_id": document_id,
                        "doc_name": filename,
                        "chunk_text": chunk,
                        "chunk_idx": idx,
                        "embedding": embedding
                    }
                )

            # Update document as processed
            db.execute(
                text("""
                    UPDATE documents
                    SET processed = TRUE, chunk_count = :chunk_count
                    WHERE document_id = :doc_id
                """),
                {
                    "chunk_count": len(chunks),
                    "doc_id": document_id
                }
            )
            db.commit()

            logger.info(f"Successfully processed document {filename} with {len(chunks)} chunks")

            return {
                "document_id": document_id,
                "filename": filename,
                "chunks": len(chunks),
                "status": "success"
            }

        except Exception as e:
            db.rollback()
            logger.error(f"Error processing document: {e}")
            raise


# Global document processor instance
document_processor = DocumentProcessor()
