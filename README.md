# Local RAG Chatbot with Database Integration (Persian Support)

A complete RAG (Retrieval-Augmented Generation) chatbot system that combines:
- **Document RAG**: Query Persian PDF documents with semantic search
- **Database Tools**: Execute predefined queries on PostgreSQL database
- **Conversation Memory**: Maintains context across chat sessions in Persian
- **100% Local**: Everything runs on your server (only LLM API calls to OpenAI)
- **Persian Language**: Full support for Farsi documents and conversations

## Features

✅ Persian PDF document ingestion and embedding
✅ Semantic search using pgvector (works with Persian)
✅ Predefined database tools (inventory, products)
✅ GPT-4o-mini powered responses in Persian
✅ Conversation memory
✅ REST API with FastAPI
✅ Session management

## Tech Stack

- **Backend**: Python 3.10+, FastAPI
- **Database**: PostgreSQL with pgvector extension
- **LLM**: OpenAI GPT-4o-mini (supports Persian)
- **Embeddings**: OpenAI text-embedding-3-small (multilingual)
- **Framework**: LangChain
- **ORM**: SQLAlchemy

## Project Structure

```
RAG_test/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI application
│   │   ├── config.py            # Configuration settings
│   │   ├── database.py          # Database connections
│   │   ├── models.py            # Pydantic models
│   │   ├── rag/
│   │   │   ├── __init__.py
│   │   │   ├── embeddings.py    # Embedding generation
│   │   │   ├── retriever.py     # RAG retrieval logic
│   │   │   ├── document_processor.py
│   │   ├── tools/
│   │   │   ├── __init__.py
│   │   │   ├── inventory_tools.py
│   │   │   ├── product_tools.py
│   │   ├── agents/
│   │   │   ├── __init__.py
│   │   │   ├── chatbot.py       # Main chatbot agent
│   │   ├── routers/
│   │   │   ├── __init__.py
│   │   │   ├── chat.py          # Chat endpoints
│   │   │   ├── documents.py     # Document endpoints
│   ├── requirements.txt
│   ├── .env.example
├── scripts/
│   ├── setup_database.sql       # Database schema
│   ├── install_pgvector.sh      # pgvector installation
├── docs/                        # Upload Persian PDFs here
├── uploads/                     # Uploaded documents storage
├── docker-compose.yml           # Optional Docker setup
```

## Installation

### Prerequisites

- Python 3.10+
- PostgreSQL 12+
- OpenAI API key

### Step 1: Install pgvector Extension

```bash
cd scripts
chmod +x install_pgvector.sh
./install_pgvector.sh
```

### Step 2: Set Up Database

```bash
# Connect to PostgreSQL
psql -U postgres

# Create database
CREATE DATABASE rag_chatbot;

# Connect to the database
\c rag_chatbot

# Run setup script
\i scripts/setup_database.sql
```

### Step 3: Install Python Dependencies

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### Step 4: Configure Environment

```bash
cp .env.example .env
# Edit .env and add your OpenAI API key
```

### Step 5: Run the Application

```bash
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

API: http://localhost:8000
Docs: http://localhost:8000/docs

## Usage Examples

### Upload Persian PDF
```bash
curl -X POST "http://localhost:8000/api/documents/upload" \
  -F "file=@/path/to/persian_document.pdf"
```

### Chat in Persian
```bash
curl -X POST "http://localhost:8000/api/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "چند عکس کوکاکولا موجود است؟",
    "session_id": "user123"
  }'
```

## Persian Language Support

- ✅ Persian text in PDFs is properly extracted
- ✅ OpenAI embeddings work excellently with Persian
- ✅ GPT-4o-mini understands and responds in Persian
- ✅ Database queries work with Persian product names
- ✅ Conversation memory maintains Persian context

## License

MIT License
