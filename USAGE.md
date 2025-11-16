# Usage Guide - RAG Chatbot

Complete guide for using the RAG chatbot system.

## Starting the Application

```bash
cd backend
source venv/bin/activate  # Activate virtual environment
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at: http://localhost:8000

## API Documentation

Interactive API documentation (Swagger UI): http://localhost:8000/docs

Alternative documentation (ReDoc): http://localhost:8000/redoc

## API Endpoints Overview

### Chat Endpoints

- `POST /api/chat` - Send a message to the chatbot
- `GET /api/chat/sessions` - List all chat sessions
- `GET /api/chat/sessions/{session_id}/history` - Get conversation history
- `DELETE /api/chat/sessions/{session_id}` - Clear session history

### Document Endpoints

- `POST /api/documents/upload` - Upload a PDF document
- `GET /api/documents` - List all uploaded documents
- `GET /api/documents/{document_id}` - Get document info
- `DELETE /api/documents/{document_id}` - Delete a document

### System Endpoints

- `GET /health` - Health check
- `GET /` - API root information

## Usage Examples

### 1. Document Management

#### Upload a PDF Document

```bash
curl -X POST "http://localhost:8000/api/documents/upload" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@/path/to/document.pdf"
```

**Python Example:**
```python
import requests

url = "http://localhost:8000/api/documents/upload"
files = {"file": open("document.pdf", "rb")}

response = requests.post(url, files=files)
print(response.json())
```

**Response:**
```json
{
  "document_id": "123e4567-e89b-12d3-a456-426614174000",
  "filename": "document.pdf",
  "file_size": 524288,
  "status": "processed",
  "message": "سند با موفقیت پردازش شد. 42 بخش ایجاد شد."
}
```

#### List All Documents

```bash
curl "http://localhost:8000/api/documents"
```

**Python Example:**
```python
import requests

response = requests.get("http://localhost:8000/api/documents")
documents = response.json()
print(f"Total documents: {documents['total']}")
```

#### Delete a Document

```bash
curl -X DELETE "http://localhost:8000/api/documents/{document_id}"
```

### 2. Chat Interactions

#### Simple Chat Query

```bash
curl -X POST "http://localhost:8000/api/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "چند عدد کوکاکولا موجود است؟",
    "session_id": "user123"
  }'
```

**Python Example:**
```python
import requests

url = "http://localhost:8000/api/chat"
data = {
    "message": "چند عدد کوکاکولا موجود است؟",
    "session_id": "user123"
}

response = requests.post(url, json=data)
result = response.json()
print(result["response"])
```

**Response:**
```json
{
  "response": "طبق بررسی موجودی، 3 عدد کوکاکولا در انبار A موجود است.",
  "session_id": "user123",
  "sources": null,
  "timestamp": "2024-01-15T10:30:00"
}
```

### 3. Sample Queries

#### Inventory Queries

```bash
# Check specific product inventory
curl -X POST "http://localhost:8000/api/chat" \
  -H "Content-Type: application/json" \
  -d '{"message": "چند عدد پپسی موجود است؟", "session_id": "user1"}'

# Check low stock products
curl -X POST "http://localhost:8000/api/chat" \
  -H "Content-Type: application/json" \
  -d '{"message": "کدام محصولات موجودی کم دارند؟", "session_id": "user1"}'

# Check product availability for order
curl -X POST "http://localhost:8000/api/chat" \
  -H "Content-Type: application/json" \
  -d '{"message": "آیا 10 عدد اسپرایت موجود است؟", "session_id": "user1"}'
```

#### Product Information Queries

```bash
# Get product details
curl -X POST "http://localhost:8000/api/chat" \
  -H "Content-Type: application/json" \
  -d '{"message": "اطلاعات محصول چیپس لیز را بده", "session_id": "user1"}'

# List all categories
curl -X POST "http://localhost:8000/api/chat" \
  -H "Content-Type: application/json" \
  -d '{"message": "دسته‌بندی‌های محصولات چیست؟", "session_id": "user1"}'

# Search by category
curl -X POST "http://localhost:8000/api/chat" \
  -H "Content-Type: application/json" \
  -d '{"message": "محصولات نوشیدنی را نشان بده", "session_id": "user1"}'

# Search by price range
curl -X POST "http://localhost:8000/api/chat" \
  -H "Content-Type: application/json" \
  -d '{"message": "محصولات با قیمت بین 2 تا 3 دلار", "session_id": "user1"}'
```

#### Document-Based Queries

After uploading PDFs:

```bash
# Ask about document content
curl -X POST "http://localhost:8000/api/chat" \
  -H "Content-Type: application/json" \
  -d '{"message": "مطابق اسناد، سیاست مرجوعی چیست؟", "session_id": "user1"}'

# General questions
curl -X POST "http://localhost:8000/api/chat" \
  -H "Content-Type: application/json" \
  -d '{"message": "روش استفاده از محصول را توضیح بده", "session_id": "user1"}'
```

### 4. Session Management

#### View All Sessions

```bash
curl "http://localhost:8000/api/chat/sessions"
```

#### View Session History

```bash
curl "http://localhost:8000/api/chat/sessions/user123/history"
```

**Python Example:**
```python
import requests

session_id = "user123"
response = requests.get(f"http://localhost:8000/api/chat/sessions/{session_id}/history")
history = response.json()

print(f"Total messages: {history['message_count']}")
for msg in history['history']:
    print(f"{msg['role']}: {msg['content'][:50]}...")
```

#### Clear Session History

```bash
curl -X DELETE "http://localhost:8000/api/chat/sessions/user123"
```

### 5. Health Check

```bash
curl "http://localhost:8000/health"
```

**Response:**
```json
{
  "status": "healthy",
  "app_name": "RAG Chatbot",
  "version": "1.0.0",
  "database_connected": true,
  "pgvector_enabled": true
}
```

## Python Client Example

Here's a complete Python client for easy integration:

```python
# rag_client.py
import requests
from typing import Dict, Any, List

class RAGChatbotClient:
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url

    def chat(self, message: str, session_id: str) -> Dict[str, Any]:
        """Send a chat message"""
        response = requests.post(
            f"{self.base_url}/api/chat",
            json={"message": message, "session_id": session_id}
        )
        response.raise_for_status()
        return response.json()

    def upload_document(self, file_path: str) -> Dict[str, Any]:
        """Upload a PDF document"""
        with open(file_path, 'rb') as f:
            response = requests.post(
                f"{self.base_url}/api/documents/upload",
                files={"file": f}
            )
        response.raise_for_status()
        return response.json()

    def list_documents(self) -> List[Dict[str, Any]]:
        """List all documents"""
        response = requests.get(f"{self.base_url}/api/documents")
        response.raise_for_status()
        return response.json()["documents"]

    def get_session_history(self, session_id: str) -> List[Dict[str, Any]]:
        """Get conversation history"""
        response = requests.get(
            f"{self.base_url}/api/chat/sessions/{session_id}/history"
        )
        response.raise_for_status()
        return response.json()["history"]

    def clear_session(self, session_id: str) -> Dict[str, Any]:
        """Clear session history"""
        response = requests.delete(
            f"{self.base_url}/api/chat/sessions/{session_id}"
        )
        response.raise_for_status()
        return response.json()

# Usage
if __name__ == "__main__":
    client = RAGChatbotClient()

    # Upload a document
    result = client.upload_document("manual.pdf")
    print(f"Uploaded: {result['filename']}")

    # Chat
    response = client.chat(
        message="چند عدد کوکاکولا موجود است؟",
        session_id="demo"
    )
    print(f"Bot: {response['response']}")

    # View history
    history = client.get_session_history("demo")
    for msg in history:
        print(f"{msg['role']}: {msg['content']}")
```

## Web Interface (JavaScript/React)

Basic example for frontend integration:

```javascript
// chatbot-api.js
const API_BASE_URL = 'http://localhost:8000';

export async function sendMessage(message, sessionId) {
  const response = await fetch(`${API_BASE_URL}/api/chat`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ message, session_id: sessionId })
  });
  return await response.json();
}

export async function uploadDocument(file) {
  const formData = new FormData();
  formData.append('file', file);

  const response = await fetch(`${API_BASE_URL}/api/documents/upload`, {
    method: 'POST',
    body: formData
  });
  return await response.json();
}

// Usage in React component
function ChatComponent() {
  const [message, setMessage] = useState('');
  const [response, setResponse] = useState('');

  const handleSend = async () => {
    const result = await sendMessage(message, 'user123');
    setResponse(result.response);
  };

  return (
    <div>
      <input value={message} onChange={e => setMessage(e.target.value)} />
      <button onClick={handleSend}>Send</button>
      <div>{response}</div>
    </div>
  );
}
```

## Best Practices

1. **Session Management**: Use consistent session IDs for the same user to maintain conversation context

2. **Document Processing**: Upload documents during off-peak hours as processing can take time

3. **Error Handling**: Always check response status and handle errors appropriately

4. **Rate Limiting**: Be mindful of OpenAI API rate limits

5. **Cleanup**: Periodically clear old sessions to save database space

## Common Use Cases

### Customer Support Bot

```python
# Upload product manuals and FAQs
client.upload_document("product_manual.pdf")
client.upload_document("faq.pdf")

# Customer queries
response = client.chat(
    "چطور می‌توانم محصول را فعال کنم؟",
    session_id="customer_456"
)
```

### Inventory Management

```python
# Check inventory before order
response = client.chat(
    "آیا 50 عدد دوریتوس موجود است؟",
    session_id="manager_1"
)

# Get low stock alert
response = client.chat(
    "کدام محصولات موجودی کمتر از 10 دارند؟",
    session_id="manager_1"
)
```

### Technical Documentation Assistant

```python
# Upload technical docs
client.upload_document("api_documentation.pdf")
client.upload_document("architecture.pdf")

# Developer queries
response = client.chat(
    "API برای احراز هویت چگونه کار می‌کند؟",
    session_id="dev_789"
)
```

## Monitoring and Debugging

Check application logs for debugging:
```bash
# The application logs to stdout
# View logs in terminal where uvicorn is running

# For production, redirect to file:
uvicorn app.main:app --host 0.0.0.0 --port 8000 > app.log 2>&1
```

Monitor database:
```sql
-- Check number of documents
SELECT COUNT(*) FROM documents;

-- Check number of embeddings
SELECT COUNT(*) FROM document_embeddings;

-- Check active sessions
SELECT * FROM chat_sessions ORDER BY updated_at DESC;

-- Check conversation history
SELECT session_id, COUNT(*) as message_count
FROM conversation_history
GROUP BY session_id;
```
