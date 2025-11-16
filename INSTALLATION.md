# Installation Guide - RAG Chatbot with Persian Support

This guide will help you install and set up the RAG chatbot system on your local server.

## Prerequisites

Before you begin, ensure you have:

- **Operating System**: Linux (Ubuntu/Debian recommended), macOS, or Windows with WSL
- **PostgreSQL**: Version 12 or higher
- **Python**: Version 3.10 or higher
- **pip**: Python package manager
- **OpenAI API Key**: Get one from https://platform.openai.com/api-keys

## Installation Steps

### Step 1: Clone or Download the Project

```bash
cd /path/to/your/projects
# If using git:
git clone <repository-url> RAG_test
cd RAG_test
```

### Step 2: Install pgvector Extension

pgvector is a PostgreSQL extension for vector similarity search.

#### Option A: Automatic Installation (Linux)

```bash
cd scripts
sudo chmod +x install_pgvector.sh
sudo ./install_pgvector.sh
```

#### Option B: Manual Installation

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install -y build-essential git postgresql-server-dev-all

cd /tmp
git clone --branch v0.5.1 https://github.com/pgvector/pgvector.git
cd pgvector
make
sudo make install

# Restart PostgreSQL
sudo systemctl restart postgresql
```

**macOS (with Homebrew):**
```bash
brew install pgvector
```

### Step 3: Create and Configure Database

```bash
# Connect to PostgreSQL
sudo -u postgres psql

# In PostgreSQL prompt:
CREATE DATABASE rag_chatbot;
\c rag_chatbot
CREATE EXTENSION vector;

# Verify installation
SELECT * FROM pg_available_extensions WHERE name = 'vector';

# Exit
\q
```

Now run the setup script:

```bash
# From project root
psql -U postgres -d rag_chatbot -f scripts/setup_database.sql
```

If you need to provide a password:
```bash
psql -U postgres -d rag_chatbot -W -f scripts/setup_database.sql
```

### Step 4: Set Up Python Environment

```bash
cd backend

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate  # On Linux/Mac
# OR
venv\Scripts\activate     # On Windows

# Upgrade pip
pip install --upgrade pip

# Install dependencies
pip install -r requirements.txt
```

### Step 5: Configure Environment Variables

```bash
# Copy the example environment file
cp .env.example .env

# Edit the .env file
nano .env  # or use your preferred editor
```

**Required configuration in `.env`:**

```env
# REQUIRED: Your OpenAI API key
OPENAI_API_KEY=sk-your-actual-api-key-here

# Database connection (adjust if needed)
DATABASE_URL=postgresql://postgres:password@localhost:5432/rag_chatbot
DB_HOST=localhost
DB_PORT=5432
DB_NAME=rag_chatbot
DB_USER=postgres
DB_PASSWORD=your_postgres_password

# Application settings (can keep defaults)
OPENAI_CHAT_MODEL=gpt-4o-mini
OPENAI_EMBEDDING_MODEL=text-embedding-3-small
CHUNK_SIZE=1000
CHUNK_OVERLAP=200
TOP_K_DOCUMENTS=4
```

**Important:**
- Replace `sk-your-actual-api-key-here` with your real OpenAI API key
- Update `DB_PASSWORD` with your PostgreSQL password
- Update `DB_USER` if you're using a different PostgreSQL user

### Step 6: Verify Installation

```bash
# Make sure you're in backend directory with venv activated
cd backend
source venv/bin/activate

# Test database connection
python -c "from app.database import test_connection, check_pgvector_extension; print('DB:', test_connection()); print('pgvector:', check_pgvector_extension())"
```

You should see:
```
DB: True
pgvector: True
```

### Step 7: Run the Application

```bash
# From backend directory with venv activated
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

You should see output like:
```
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### Step 8: Test the API

Open your browser and go to:
- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health
- **Root**: http://localhost:8000

You should see the interactive API documentation (Swagger UI).

## Quick Test

### 1. Upload a Test PDF

Create a simple test PDF or use an existing one, then:

```bash
curl -X POST "http://localhost:8000/api/documents/upload" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@/path/to/your/document.pdf"
```

### 2. Chat with Sample Data

The database comes with sample product data. Try this:

```bash
curl -X POST "http://localhost:8000/api/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "چند عدد کوکاکولا موجود است؟",
    "session_id": "test123"
  }'
```

You should get a response in Persian about Coca-Cola inventory.

### 3. Try Different Queries

```bash
# Get all categories
curl -X POST "http://localhost:8000/api/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "دسته‌بندی‌های محصولات چیست؟",
    "session_id": "test123"
  }'

# Check low stock
curl -X POST "http://localhost:8000/api/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "کدام محصولات موجودی کم دارند؟",
    "session_id": "test123"
  }'

# Product info
curl -X POST "http://localhost:8000/api/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "اطلاعات محصول پپسی را بده",
    "session_id": "test123"
  }'
```

## Troubleshooting

### pgvector extension not found

**Error:** `pgvector extension is NOT installed`

**Solution:**
```bash
# Connect to database
psql -U postgres -d rag_chatbot

# Run:
CREATE EXTENSION IF NOT EXISTS vector;

# Verify:
\dx
```

### Database connection failed

**Error:** `could not connect to server`

**Solutions:**
1. Check if PostgreSQL is running:
   ```bash
   sudo systemctl status postgresql
   sudo systemctl start postgresql  # if not running
   ```

2. Verify your credentials in `.env` file

3. Test connection:
   ```bash
   psql -U postgres -d rag_chatbot
   ```

### OpenAI API errors

**Error:** `Incorrect API key provided` or `Invalid API key`

**Solution:**
- Verify your API key in `.env` file
- Make sure there are no extra spaces or quotes
- Check your OpenAI account has credits

### Import errors

**Error:** `ModuleNotFoundError: No module named 'app'`

**Solution:**
```bash
# Make sure you're in the backend directory
cd backend

# Make sure venv is activated
source venv/bin/activate

# Reinstall requirements
pip install -r requirements.txt
```

### PDF processing errors

**Error:** Issues with PDF text extraction

**Solution:**
```bash
# Install poppler-utils (for PDF processing)
sudo apt-get install poppler-utils  # Ubuntu/Debian
brew install poppler                 # macOS
```

## Optional: Docker Installation

If you prefer Docker (includes everything):

```bash
# Create .env file first with your OPENAI_API_KEY

# Start everything
docker-compose up -d

# View logs
docker-compose logs -f api

# Stop
docker-compose down
```

## Next Steps

1. **Upload your Persian PDFs** to the `docs/` directory
2. **Process them** via the API
3. **Start chatting** and asking questions
4. **Customize** the tools and prompts for your specific use case

## Production Deployment

For production:

1. Set `DEBUG=False` in `.env`
2. Use a production WSGI server (included: uvicorn)
3. Set up nginx as reverse proxy
4. Enable SSL/TLS
5. Set proper CORS origins in `app/main.py`
6. Set up monitoring and logging
7. Regular database backups

## Support

If you encounter issues:
1. Check the logs: The application logs are printed to stdout
2. Verify all environment variables are set correctly
3. Ensure PostgreSQL and pgvector are properly installed
4. Check your OpenAI API key and credits

## Security Notes

- Never commit `.env` file to version control
- Keep your OpenAI API key secure
- In production, use proper authentication
- Limit CORS to specific origins
- Use strong PostgreSQL passwords
