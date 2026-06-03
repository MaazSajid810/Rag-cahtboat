# 🚀 RAG Chatbot - Complete Setup Guide

## 📋 Table of Contents
1. [System Requirements](#system-requirements)
2. [Backend Setup](#backend-setup)
3. [Frontend Setup](#frontend-setup)
4. [Running the Application](#running-the-application)
5. [Testing](#testing)
6. [Deployment](#deployment)
7. [Troubleshooting](#troubleshooting)

---

## 💻 System Requirements

### Minimum Requirements
- **OS**: Windows 10+, macOS 10.15+, or Ubuntu 20.04+
- **Python**: 3.10 or higher
- **Node.js**: 16.0 or higher
- **npm**: 8.0 or higher
- **RAM**: 4GB minimum (8GB recommended)
- **Disk Space**: 5GB free

### Required API Keys
- **OpenAI API Key** - Get from https://platform.openai.com/api-keys
  - Min credits: $5 (for testing)
  - Recommended: $20+ (for production)

---

## ⚙️ Backend Setup (Python + FastAPI)

### Step 1: Navigate to Backend
```bash
cd backend
```

### Step 2: Create Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables
Create `.env` file in `backend/` folder:

```env
# OpenAI API Configuration
OPENAI_API_KEY=sk-proj-your_actual_key_here

# JWT & Security
SECRET_KEY=your-super-secret-key-change-in-production
ADMIN_PASSWORD=admin123

# Database Paths
DATABASE_PATH=./rag_chatbot.db
CHROMA_DB_PATH=./chroma_db
UPLOAD_FOLDER=./uploaded_docs

# LLM Configuration
LLM_MODEL=gpt-4o-mini
TEMPERATURE=0.7
MAX_TOKENS=2000
```

### Step 5: Initialize Database
```bash
python -c "from database import init_db; init_db(); print('✅ Database initialized!')"
```

### Step 6: Start Backend Server
```bash
python main.py
```

**Expected Output:**
```
INFO:     Will watch for changes in these directories: ['D:\\projects\\rag chatboat\\backend']
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
```

✅ **Backend is ready at:** `http://localhost:8000`

---

## 🎨 Frontend Setup (React + Vite)

### Step 1: Navigate to Frontend
```bash
cd frontend
```

### Step 2: Install Dependencies
```bash
npm install
```

### Step 3: Create Environment File
Create `.env` file in `frontend/` folder:

```env
VITE_API_URL=http://localhost:8000
```

### Step 4: Start Development Server
```bash
npm run dev
```

**Expected Output:**
```
VITE v4.5.0  ready in 300 ms

➜  Local:   http://localhost:5173/
➜  press h to show help
```

✅ **Frontend is ready at:** `http://localhost:5173`

---

## 🎯 Running the Application

### Terminal 1: Backend
```bash
cd backend
source venv/bin/activate  # or venv\Scripts\activate on Windows
python main.py
```

### Terminal 2: Frontend
```bash
cd frontend
npm run dev
```

### Access the App
1. **Main App**: http://localhost:5173
2. **API Docs**: http://localhost:8000/docs (Swagger UI)
3. **API Redoc**: http://localhost:8000/redoc

---

## 🧪 Testing

### Test Backend Health
```bash
curl http://localhost:8000/api/health
```

### Test Login
```bash
curl -X POST http://localhost:8000/api/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}'
```

### Test Document Upload (with token)
```bash
# First get token, then:
curl -X POST http://localhost:8000/api/upload \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "file=@sample.pdf"
```

---

## 📦 Docker Deployment

### Option 1: Docker Compose (Recommended)

```bash
# Build and run both services
docker-compose up --build
```

### Option 2: Individual Docker Containers

**Backend:**
```bash
cd backend
docker build -t rag-chatbot-backend .
docker run -p 8000:8000 --env-file .env rag-chatbot-backend
```

**Frontend:**
```bash
cd frontend
docker build -t rag-chatbot-frontend .
docker run -p 5173:5173 rag-chatbot-frontend
```

---

## 🔐 Default Credentials

| User Type | Username | Password |
|-----------|----------|----------|
| Admin | `admin` | `admin123` |
| User | `user` | `user123` |

**⚠️ Change these in `.env` for production!**

---

## 📁 Project Structure

```
rag-chatboat/
├── backend/                 # Python FastAPI backend
│   ├── main.py             # API entry point
│   ├── auth.py             # Authentication
│   ├── database.py         # SQLite database
│   ├── embeddings.py       # ChromaDB vectors
│   ├── ingestion.py        # Document processing
│   ├── llm.py              # AI chain
│   ├── retriever.py        # Vector search
│   ├── requirements.txt    # Python dependencies
│   └── .env                # Environment variables
│
├── frontend/               # React + Vite frontend
│   ├── src/
│   │   ├── pages/         # Page components
│   │   ├── components/    # UI components
│   │   ├── services/      # API services
│   │   └── App.jsx        # Main router
│   ├── package.json       # Node dependencies
│   └── .env               # Environment variables
│
└── docker-compose.yml     # Docker orchestration
```

---

## 🚨 Troubleshooting

### Backend Won't Start

**Error: "OpenAI API key not found"**
```bash
# Solution: Add OPENAI_API_KEY to .env file
echo "OPENAI_API_KEY=sk-..." >> backend/.env
```

**Error: "Port 8000 already in use"**
```bash
# Windows: Find and kill process
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# macOS/Linux
lsof -i :8000
kill -9 <PID>
```

**Error: "Database locked"**
```bash
# Solution: Delete old database and restart
cd backend
rm rag_chatbot.db
python main.py
```

### Frontend Won't Connect

**Error: "Network Error" in chat**
```
Solution: 
1. Check backend is running on port 8000
2. Verify VITE_API_URL in frontend/.env
3. Check browser console for CORS errors
4. Try accessing http://localhost:8000/api/health
```

**Error: "Module not found"**
```bash
# Solution: Reinstall dependencies
cd frontend
rm -rf node_modules
npm install
```

### Database Issues

**Reset Database**
```bash
cd backend
python scripts/reset_db.py
```

**Clear Vector Store**
```bash
cd backend
rm -rf chroma_db
python main.py  # Will recreate on next run
```

---

## 🔄 Common Commands

### Backend
```bash
# Activate virtual environment
source venv/bin/activate

# Install new package
pip install package-name

# Generate requirements
pip freeze > requirements.txt

# Run tests
python -m pytest

# Format code
black .
```

### Frontend
```bash
# Install dependencies
npm install

# Start dev server
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview

# Lint code
npm run lint

# Format code
npm run format
```

---

## 🌐 Deployment Checklist

- [ ] Change default credentials in `.env`
- [ ] Set `SECRET_KEY` to a strong random string
- [ ] Enable CORS for frontend domain
- [ ] Set up SSL/HTTPS certificates
- [ ] Configure database backups
- [ ] Monitor API logs and errors
- [ ] Set up rate limiting
- [ ] Test with production data
- [ ] Set up monitoring/alerting
- [ ] Create admin user for production

---

## 📊 Performance Tips

1. **Database**: Implement connection pooling
2. **Vectors**: Use approximate nearest neighbors (ANN) for large datasets
3. **Caching**: Cache frequently accessed documents
4. **Frontend**: Enable code splitting and lazy loading
5. **API**: Add pagination for large result sets
6. **Monitoring**: Use APM tools to track performance

---

## 🆘 Getting Help

If you encounter issues:

1. **Check logs**: Look at terminal output for errors
2. **Test endpoints**: Use Swagger UI at `http://localhost:8000/docs`
3. **Browser console**: Check for client-side errors (F12)
4. **Database**: Verify data with SQLite browser
5. **API**: Test with curl or Postman

---

## 📚 Additional Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [React Documentation](https://react.dev/)
- [LangChain Documentation](https://python.langchain.com/)
- [ChromaDB Documentation](https://docs.trychroma.com/)
- [OpenAI API Reference](https://platform.openai.com/docs/)

---

**Happy Building! 🚀**

For detailed project structure, see `PROJECT_STRUCTURE.md`
