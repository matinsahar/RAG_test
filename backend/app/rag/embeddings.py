"""Embedding generation using OpenAI"""

from typing import List
from openai import OpenAI
from app.config import settings
from loguru import logger

# Initialize OpenAI client
client = OpenAI(api_key=settings.OPENAI_API_KEY)


class EmbeddingService:
    """Service for generating embeddings using OpenAI"""

    def __init__(self):
        self.model = settings.OPENAI_EMBEDDING_MODEL
        self.dimension = settings.EMBEDDING_DIMENSION

    def generate_embedding(self, text: str) -> List[float]:
        """
        Generate embedding for a single text.

        Args:
            text: Text to embed (supports Persian and English)

        Returns:
            List of floats representing the embedding vector
        """
        try:
            # Replace newlines with spaces for better embedding
            text = text.replace("\n", " ").strip()

            if not text:
                logger.warning("Empty text provided for embedding")
                return [0.0] * self.dimension

            response = client.embeddings.create(
                model=self.model,
                input=text
            )

            embedding = response.data[0].embedding
            logger.debug(f"Generated embedding for text of length {len(text)}")
            return embedding

        except Exception as e:
            logger.error(f"Error generating embedding: {e}")
            raise

    def generate_embeddings_batch(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for multiple texts in batch.

        Args:
            texts: List of texts to embed

        Returns:
            List of embedding vectors
        """
        try:
            # Clean texts
            cleaned_texts = [text.replace("\n", " ").strip() for text in texts]

            # Filter out empty texts
            non_empty_texts = [t for t in cleaned_texts if t]

            if not non_empty_texts:
                logger.warning("No non-empty texts to embed")
                return []

            response = client.embeddings.create(
                model=self.model,
                input=non_empty_texts
            )

            embeddings = [item.embedding for item in response.data]
            logger.info(f"Generated {len(embeddings)} embeddings in batch")
            return embeddings

        except Exception as e:
            logger.error(f"Error generating batch embeddings: {e}")
            raise


# Global embedding service instance
embedding_service = EmbeddingService()
