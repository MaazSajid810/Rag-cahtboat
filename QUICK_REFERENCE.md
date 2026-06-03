# 🔧 Developer Quick Reference Guide

## 🚀 Quick Start (30 seconds)

### Terminal 1 - Backend
```bash
cd backend
source venv/bin/activate  # Windows: venv\Scripts\activate
python main.py
```

### Terminal 2 - Frontend
```bash
cd frontend
npm run dev
```

### Access
- **App**: http://localhost:5173
- **API Docs**: http://localhost:8000/docs

---

## 👤 Default Login Credentials

```
Admin:
  Username: admin
  Password: admin123

User:
  Username: user
  Password: user123
```

---

## 📝 Backend API Endpoints

### Authentication
```
POST   /api/login                          # Login & get JWT token
```

### Documents
```
GET    /api/documents                      # List all documents
POST   /api/upload                         # Upload document
DELETE /api/documents/{filename}           # Delete document
```

### Chat
```
POST   /api/chat                           # Send message & get response
POST   /api/search                         # Search documents
GET    /api/chat-history                   # Get all conversations
GET    /api/chat-history/{conversation_id} # Get specific conversation
DELETE /api/chat-history/{conversation_id} # Delete conversation
```

### Health
```
GET    /api/health                         # Check API status
```

---

## 📁 Important File Locations

### Backend
| File | Purpose |
|------|---------|
| `backend/main.py` | All API routes |
| `backend/auth.py` | JWT token management |
| `backend/database.py` | SQLite CRUD operations |
| `backend/embeddings.py` | ChromaDB vector store |
| `backend/llm.py` | OpenAI RAG chain |
| `backend/.env` | API keys & secrets |

### Frontend
| File | Purpose |
|------|---------|
| `frontend/src/App.jsx` | Router configuration |
| `frontend/src/pages/ChatPage.jsx` | Main chat interface |
| `frontend/src/pages/AdminPage.jsx` | Admin dashboard |
| `frontend/src/services/api.js` | Axios instance |

---

## 🐛 Common Issues & Fixes

### Backend Issues

**Port 8000 in use**
```bash
# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# macOS/Linux
lsof -i :8000
kill -9 <PID>
```

**OpenAI API Key Error**
```bash
# Add to backend/.env
OPENAI_API_KEY=sk-proj-your-actual-key
```

**Database Locked**
```bash
cd backend && rm rag_chatbot.db && python main.py
```

### Frontend Issues

**Network Error / Can't reach backend**
```bash
# Check if backend is running:
curl http://localhost:8000/api/health

# Check frontend/.env
cat .env  # Should have VITE_API_URL=http://localhost:8000
```

**npm install fails**
```bash
rm -rf node_modules package-lock.json
npm install
```

---

## 🧪 Testing Endpoints

### Test Backend
```bash
# Health check
curl http://localhost:8000/api/health

# Login
curl -X POST http://localhost:8000/api/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}'

# List documents
curl http://localhost:8000/api/documents \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### Test Frontend
```bash
# Open in browser
http://localhost:5173

# Login with admin:admin123
# Try uploading a PDF
# Send a message
```

---

## 📊 Database Schema Quick Reference

### Users
```sql
CREATE TABLE users (
  id INTEGER PRIMARY KEY,
  username TEXT UNIQUE NOT NULL,
  password_hash TEXT NOT NULL,
  role TEXT NOT NULL  -- 'admin' or 'user'
)
```

### Documents
```sql
CREATE TABLE documents (
  id INTEGER PRIMARY KEY,
  filename TEXT UNIQUE NOT NULL,
  upload_date TEXT NOT NULL,
  chunk_count INTEGER,
  uploaded_by TEXT
)
```

### Chat History
```sql
CREATE TABLE chat_history (
  id INTEGER PRIMARY KEY,
  role TEXT NOT NULL,        -- 'user' or 'assistant'
  content TEXT NOT NULL,
  sources TEXT,              -- JSON string
  conversation_id TEXT,
  username TEXT,
  timestamp DATETIME
)
```

---

## 🔑 Environment Variables

### Backend `.env`
```env
OPENAI_API_KEY=sk-proj-...
SECRET_KEY=random-secret-key
ADMIN_PASSWORD=admin123
DATABASE_PATH=./rag_chatbot.db
CHROMA_DB_PATH=./chroma_db
LLM_MODEL=gpt-4o-mini
TEMPERATURE=0.7
```

### Frontend `.env`
```env
VITE_API_URL=http://localhost:8000
```

---

## 🎯 Development Workflow

### Adding a New API Endpoint

**1. Create in `backend/main.py`:**
```python
@app.post("/api/new-endpoint")
async def new_endpoint(request: YourRequest, user: dict = Depends(get_current_user)):
    """Your endpoint description"""
    try:
        # Your logic here
        return {"status": "success", "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
```

**2. Call from frontend:**
```javascript
// In frontend/src/services/api.js or component
const response = await api.post('/api/new-endpoint', {
  // your data
}, {
  headers: { Authorization: `Bearer ${token}` }
});
```

### Adding a New React Component

**1. Create component:**
```javascript
// src/components/MyComponent.jsx
export function MyComponent({ prop1, prop2 }) {
  return (
    <div className="...">
      {/* Your JSX */}
    </div>
  );
}
```

**2. Import and use:**
```javascript
import { MyComponent } from '../components/MyComponent';

export function MyPage() {
  return <MyComponent prop1="value" prop2="value" />;
}
```

---

## 🚀 Build & Deploy

### Build Frontend
```bash
cd frontend
npm run build
# Output: dist/
```

### Build Docker Images
```bash
# Backend
cd backend
docker build -t rag-backend .

# Frontend
cd frontend
docker build -t rag-frontend .
```

### Run with Docker Compose
```bash
docker-compose up --build
```

---

## 📈 Performance Monitoring

### Backend
```python
# Check logs
tail -f backend.log

# Monitor with uvicorn reload
python main.py --reload
```

### Frontend
```bash
# Check performance
npm run build -- --analyze

# Monitor with Vite
npm run dev
```

---

## 🔒 Security Checklist

- [ ] Change `ADMIN_PASSWORD` in `.env`
- [ ] Change `SECRET_KEY` to random string
- [ ] Enable HTTPS in production
- [ ] Add rate limiting
- [ ] Validate all inputs
- [ ] Use environment variables for secrets
- [ ] Enable CORS properly (not *)
- [ ] Add request/response logging
- [ ] Implement API key rotation
- [ ] Monitor for suspicious activity

---

## 📞 Git Commands

```bash
# Initial setup
git init
git add .
git commit -m "Initial commit"

# Daily workflow
git status
git add .
git commit -m "Description of changes"
git push origin main

# Check history
git log --oneline
git diff HEAD~1
```

---

## 💾 Backup Commands

### Backup Database
```bash
# SQLite
cp backend/rag_chatbot.db backend/rag_chatbot.db.backup

# Vector store
cp -r backend/chroma_db backend/chroma_db.backup
```

### Export Chat History
```bash
sqlite3 backend/rag_chatbot.db "SELECT * FROM chat_history;" > backup.csv
```

---

## 🎓 Key Concepts

### What is RAG?
- **R**etrieval - Find relevant documents
- **A**ugmented - Add to prompt
- **G**eneration - Generate response with context

### Vector Embeddings
- Text → Numbers (embeddings)
- Stored in ChromaDB
- Used for similarity search

### Chunks
- Documents split into 1000-char chunks
- 200-char overlap for context
- Each chunk is embedded separately

### Conversation ID
- Groups messages together
- Allows multi-turn conversations
- Used for history tracking

---

## 🆘 Emergency Procedures

### Clear Everything & Start Fresh
```bash
# Backend
cd backend
rm -rf chroma_db rag_chatbot.db __pycache__
python -c "from database import init_db; init_db()"
python main.py

# Frontend (in new terminal)
cd frontend
rm -rf node_modules dist
npm install
npm run dev
```

### Reset Admin Password
```bash
# Edit backend/.env
ADMIN_PASSWORD=newpassword123

# Restart backend
```

### Check System Health
```bash
# Backend health
curl http://localhost:8000/api/health

# Test login
curl -X POST http://localhost:8000/api/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}'

# Frontend loads
curl http://localhost:5173
```

---

## 📚 Documentation Files

- `README.md` - Project overview
- `SETUP_GUIDE.md` - Complete setup instructions
- `PROJECT_STRUCTURE.md` - File organization
- `QUICK_REFERENCE.md` - This file!

---

**Happy Coding! 🚀**

Last updated: April 2026
