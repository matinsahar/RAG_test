# Quick Start Guide - RAG Chatbot

Get up and running in 5 minutes!

## Prerequisites

- PostgreSQL installed and running
- Python 3.10+
- OpenAI API key

## Installation (5 Steps)

### 1. Install pgvector

```bash
cd scripts
sudo chmod +x install_pgvector.sh
sudo ./install_pgvector.sh
sudo systemctl restart postgresql
```

### 2. Create Database

```bash
sudo -u postgres psql
```

In PostgreSQL:
```sql
CREATE DATABASE rag_chatbot;
\c rag_chatbot
CREATE EXTENSION vector;
\q
```

Run setup script:
```bash
psql -U postgres -d rag_chatbot -f scripts/setup_database.sql
```

### 3. Install Python Dependencies

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 4. Configure Environment

```bash
cp .env.example .env
nano .env
```

Update these lines:
```
OPENAI_API_KEY=sk-your-actual-key-here
DB_PASSWORD=your_postgres_password
```

### 5. Run the Application

```bash
uvicorn app.main:app --reload
```

## Test It Out

### Open in Browser

Go to: http://localhost:8000/docs

### Try a Query

```bash
curl -X POST "http://localhost:8000/api/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "چند عدد کوکاکولا موجود است؟",
    "session_id": "test"
  }'
```

You should get a Persian response about Coca-Cola inventory!

### Upload a PDF

```bash
curl -X POST "http://localhost:8000/api/documents/upload" \
  -F "file=@yourfile.pdf"
```

## What's Next?

- Read [INSTALLATION.md](INSTALLATION.md) for detailed setup
- Read [USAGE.md](USAGE.md) for API examples
- Check [README.md](README.md) for architecture overview

## Troubleshooting

**Database connection error?**
- Check PostgreSQL is running: `sudo systemctl status postgresql`
- Verify credentials in `.env`

**pgvector not found?**
- Run: `psql -U postgres -d rag_chatbot -c "CREATE EXTENSION vector;"`

**OpenAI error?**
- Check your API key in `.env`
- Verify you have credits: https://platform.openai.com/usage

## Support

For detailed troubleshooting, see the Troubleshooting section in [INSTALLATION.md](INSTALLATION.md)

---

**That's it!** You now have a fully functional RAG chatbot with Persian support! 🎉
