"""RAG retrieval logic - semantic search using pgvector"""

from typing import List, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import text
from loguru import logger

from app.config import settings
from app.rag.embeddings import embedding_service


class RAGRetriever:
    """Retrieves relevant document chunks using vector similarity search"""

    def __init__(self):
        self.top_k = settings.TOP_K_DOCUMENTS

    def retrieve_relevant_chunks(
        self,
        db: Session,
        query: str,
        top_k: int = None
    ) -> List[Dict[str, Any]]:
        """
        Retrieve most relevant document chunks for a query.

        Uses cosine similarity to find similar chunks in the vector database.

        Args:
            db: Database session
            query: User query (in Persian or English)
            top_k: Number of top results to return (default: from settings)

        Returns:
            List of relevant chunks with metadata and similarity scores
        """
        try:
            if top_k is None:
                top_k = self.top_k

            # Generate embedding for the query
            logger.info(f"Generating embedding for query: {query[:50]}...")
            query_embedding = embedding_service.generate_embedding(query)

            # Perform vector similarity search
            # Using cosine distance (1 - cosine_similarity)
            result = db.execute(
                text("""
                    SELECT
                        id,
                        document_id,
                        document_name,
                        chunk_text,
                        chunk_index,
                        1 - (embedding <=> :query_embedding) as similarity
                    FROM document_embeddings
                    ORDER BY embedding <=> :query_embedding
                    LIMIT :top_k
                """),
                {
                    "query_embedding": query_embedding,
                    "top_k": top_k
                }
            )

            chunks = []
            for row in result:
                chunks.append({
                    "id": row[0],
                    "document_id": row[1],
                    "document_name": row[2],
                    "chunk_text": row[3],
                    "chunk_index": row[4],
                    "similarity": float(row[5])
                })

            logger.info(f"Retrieved {len(chunks)} relevant chunks")

            # Log similarity scores for debugging
            if chunks:
                logger.debug(
                    f"Similarity scores: {[f'{c['similarity']:.3f}' for c in chunks[:3]]}"
                )

            return chunks

        except Exception as e:
            logger.error(f"Error retrieving chunks: {e}")
            raise

    def format_context_for_llm(self, chunks: List[Dict[str, Any]]) -> str:
        """
        Format retrieved chunks into context for LLM.

        Args:
            chunks: List of retrieved chunks

        Returns:
            Formatted context string
        """
        if not chunks:
            return ""

        context_parts = []
        for i, chunk in enumerate(chunks, 1):
            context_parts.append(
                f"[Document: {chunk['document_name']}, "
                f"Chunk {chunk['chunk_index']}, "
                f"Relevance: {chunk['similarity']:.2f}]\n"
                f"{chunk['chunk_text']}\n"
            )

        context = "\n---\n".join(context_parts)
        logger.debug(f"Formatted context with {len(chunks)} chunks")
        return context

    def get_sources(self, chunks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Extract source information from chunks.

        Args:
            chunks: List of retrieved chunks

        Returns:
            List of source documents with relevance scores
        """
        sources = []
        seen_docs = set()

        for chunk in chunks:
            doc_name = chunk['document_name']
            if doc_name not in seen_docs:
                sources.append({
                    "document": doc_name,
                    "relevance": round(chunk['similarity'], 3)
                })
                seen_docs.add(doc_name)

        return sources


# Global retriever instance
rag_retriever = RAGRetriever()
