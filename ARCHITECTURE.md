# 🏗️ RAG Chatbot - System Architecture

## 📊 Complete System Diagram

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         USER BROWSER                                    │
│                    http://localhost:5173                                │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│  ┌─────────────────────────────────────────────────────────────────┐   │
│  │              FRONTEND (React + Vite)                            │   │
│  │                                                                 │   │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │   │
│  │  │ LoginPage    │  │ ChatPage     │  │ AdminPage    │         │   │
│  │  │              │  │              │  │              │         │   │
│  │  │ ✓ Auth       │  │ ✓ Messages   │  │ ✓ Stats      │         │   │
│  │  │ ✓ Login      │  │ ✓ Chat Input │  │ ✓ Documents  │         │   │
│  │  │ ✓ Token Mgmt │  │ ✓ Upload     │  │ ✓ History    │         │   │
│  │  │              │  │ ✓ Sources    │  │ ✓ Dashboard  │         │   │
│  │  └──────────────┘  └──────────────┘  └──────────────┘         │   │
│  │                                                                 │   │
│  │  ┌──────────────────────────────────────────────────────────┐ │   │
│  │  │            Services (Axios API)                         │ │   │
│  │  │ • api.js (HTTP client + interceptors)                  │ │   │
│  │  │ • chatService.js (chat API calls)                      │ │   │
│  │  │ • authService.js (auth API calls)                      │ │   │
│  │  └──────────────────────────────────────────────────────────┘ │   │
│  │                           ↓                                    │   │
│  │              HTTP Requests (Authorization)                     │   │
│  │                                                                 │   │
│  └─────────────────────────────────────────────────────────────────┘   │
│                                                                          │
└─────────────────────────────────────────────────────────────────────────┘
                                ↓
                  HTTP: http://localhost:8000
                                ↓
┌─────────────────────────────────────────────────────────────────────────┐
│                      BACKEND (FastAPI)                                  │
│                   http://localhost:8000                                 │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│  ┌─────────────────────────────────────────────────────────────────┐   │
│  │              API Routes (main.py)                               │   │
│  │                                                                 │   │
│  │  POST   /api/login          →  auth.py  (JWT Token)            │   │
│  │  GET    /api/documents      →  database.py  (List docs)        │   │
│  │  POST   /api/upload         →  ingestion.py  (Process doc)     │   │
│  │  DELETE /api/documents/{fn} →  embeddings.py  (Delete vectors) │   │
│  │  POST   /api/chat           →  llm.py  (RAG chain)             │   │
│  │  GET    /api/chat-history   →  database.py  (Get messages)     │   │
│  │  POST   /api/search         →  retriever.py  (Search)          │   │
│  │  GET    /api/health         →  Health check                    │   │
│  │                                                                 │   │
│  └─────────────────────────────────────────────────────────────────┘   │
│                                                                          │
│  ┌──────────────────────┐  ┌──────────────────────┐                    │
│  │  CORE MODULES        │  │  DATA STORAGE        │                    │
│  │                      │  │                      │                    │
│  │ ✓ auth.py           │  │ ✓ rag_chatbot.db     │                    │
│  │   JWT tokens        │  │   (SQLite)           │                    │
│  │   User validation   │  │   • Users            │                    │
│  │                      │  │   • Documents        │                    │
│  │ ✓ llm.py            │  │   • Chat History     │                    │
│  │   RAG chain         │  │                      │                    │
│  │   Prompts           │  │ ✓ chroma_db/         │                    │
│  │                      │  │   (Vector Store)     │                    │
│  │ ✓ ingestion.py      │  │   • Embeddings       │                    │
│  │   Load documents    │  │   • Chunks           │                    │
│  │   Split chunks      │  │                      │                    │
│  │                      │  │ ✓ .env               │                    │
│  │ ✓ embeddings.py     │  │   • Secrets          │                    │
│  │   OpenAI embed      │  │   • Keys             │                    │
│  │   ChromaDB store    │  │                      │                    │
│  │                      │  │                      │                    │
│  │ ✓ retriever.py      │  │                      │                    │
│  │   Vector search     │  │                      │                    │
│  │   Similarity        │  │                      │                    │
│  │                      │  │                      │                    │
│  │ ✓ database.py       │  │                      │                    │
│  │   CRUD operations   │  │                      │                    │
│  │   Queries           │  │                      │                    │
│  │                      │  │                      │                    │
│  │ ✓ config.py         │  │                      │                    │
│  │   Settings          │  │                      │                    │
│  │                      │  │                      │                    │
│  │ ✓ models.py         │  │                      │                    │
│  │   Pydantic schemas  │  │                      │                    │
│  │                      │  │                      │                    │
│  └──────────────────────┘  └──────────────────────┘                    │
│                                                                          │
│  ┌──────────────────────────────────────────────────────────────────┐  │
│  │         EXTERNAL SERVICES (API Calls)                           │  │
│  │                                                                  │  │
│  │  OpenAI API (Embeddings + Chat Completion)                      │  │
│  │      ↓                                                           │  │
│  │  • Embed documents (256 dimensions)                             │  │
│  │  • Generate responses (GPT-4o-mini)                             │  │
│  │                                                                  │  │
│  └──────────────────────────────────────────────────────────────────┘  │
│                                                                          │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 🔄 Data Flow Diagram

### **User Chat Flow**

```
User Types Message
        ↓
Frontend (ChatPage.jsx)
        ↓
    POST /api/chat
        ↓
Backend (main.py)
        ├─→ authentication check (auth.py)
        │       ↓
        │   verify JWT token
        │
        ├─→ retriever.py
        │       ↓
        │   similarity search
        │   in ChromaDB vectors
        │       ↓
        │   get top_k chunks
        │
        ├─→ llm.py
        │       ↓
        │   build RAG prompt:
        │   [Context + Question]
        │       ↓
        │   call OpenAI API
        │       ↓
        │   get response
        │
        ├─→ database.py
        │       ↓
        │   save message
        │   to SQLite
        │
        └─→ Response to Frontend
                ↓
Frontend displays:
├─ User message
├─ AI response
└─ Source citations
```

---

### **Document Upload Flow**

```
User uploads PDF
        ↓
Frontend (DocumentPanel.jsx)
        ↓
    POST /api/upload
        ↓
Backend (main.py)
        ├─→ authentication
        │
        ├─→ ingestion.py
        │       ↓
        │   load PDF
        │   split into chunks
        │   (1000 chars, 200 overlap)
        │
        ├─→ embeddings.py
        │       ↓
        │   call OpenAI embeddings
        │   for each chunk
        │       ↓
        │   store in ChromaDB
        │
        ├─→ database.py
        │       ↓
        │   save metadata:
        │   - filename
        │   - chunk count
        │   - upload date
        │
        └─→ Success response
                ↓
Frontend shows:
├─ Upload confirmation
├─ Chunk count
└─ Add to document list
```

---

### **Login Flow**

```
User enters credentials
        ↓
Frontend (LoginPage.jsx)
        ↓
    POST /api/login
        ↓
Backend (main.py)
        ├─→ database.py
        │       ↓
        │   verify user
        │   check password
        │
        ├─→ auth.py
        │       ↓
        │   create JWT token
        │   payload: {username, role, exp}
        │
        └─→ Return token
                ↓
Frontend:
├─ Save token to localStorage
├─ Save username to localStorage
└─ Redirect to /chat
```

---

## 🗄️ Database Schema

```
┌─────────────────────────────────────┐
│        USERS TABLE                  │
├─────────────────────────────────────┤
│ id (PK)         INTEGER             │
│ username        TEXT UNIQUE         │
│ password_hash   TEXT                │
│ role            TEXT ('admin'|'user')
└─────────────────────────────────────┘

┌──────────────────────────────────────┐
│     DOCUMENTS TABLE                  │
├──────────────────────────────────────┤
│ id (PK)         INTEGER              │
│ filename        TEXT UNIQUE          │
│ upload_date     TEXT                 │
│ chunk_count     INTEGER              │
│ uploaded_by     TEXT (FK: username)  │
└──────────────────────────────────────┘

┌────────────────────────────────────────────┐
│     CHAT_HISTORY TABLE                     │
├────────────────────────────────────────────┤
│ id (PK)             INTEGER                │
│ role                TEXT ('user'/'assist')│
│ content             TEXT                   │
│ sources             TEXT (JSON)            │
│ conversation_id     TEXT                   │
│ username            TEXT (FK: username)    │
│ timestamp           DATETIME               │
└────────────────────────────────────────────┘
```

---

## 🔐 Authentication Flow

```
User Login
    ↓
Username + Password
    ↓
Verify in Database (database.py)
    ↓
Create JWT Token (auth.py)
    ├─ sub (username)
    ├─ type (admin|user)
    ├─ exp (expiration)
    └─ iat (issued at)
    ↓
Return Token to Frontend
    ↓
Frontend stores in localStorage
    ↓
Every API request:
├─ Include Authorization: Bearer <token>
├─ Backend verifies token (auth.py)
├─ Extract user info
└─ Grant/Deny access
```

---

## 🎯 Component Relationship Map

```
┌─────────────────────────────────────────────┐
│         App.jsx (Router)                    │
│                                             │
│  ┌──────────────┬────────────────────────┐ │
│  │ LoginPage    │ Protected Routes       │ │
│  │              │                        │ │
│  │  • Form      │  ┌─────────────────┐  │ │
│  │  • Auth      │  │ ChatPage        │  │ │
│  │  • Redirect  │  │  • ChatWindow   │  │ │
│  │              │  │  • ChatInput    │  │ │
│  │              │  │  • DocPanel     │  │ │
│  │              │  │  • Navbar       │  │ │
│  │              │  └─────────────────┘  │ │
│  │              │                        │ │
│  │              │  ┌─────────────────┐  │ │
│  │              │  │ AdminPage       │  │ │
│  │              │  │ (Admin only)    │  │ │
│  │              │  │ • Stats         │  │ │
│  │              │  │ • DocPanel      │  │ │
│  │              │  │ • Management    │  │ │
│  │              │  └─────────────────┘  │ │
│  │              │                        │ │
│  │              │  ┌─────────────────┐  │ │
│  │              │  │ HistoryPage     │  │ │
│  │              │  │ (Admin only)    │  │ │
│  │              │  │ • Conversations │  │ │
│  │              │  │ • Messages      │  │ │
│  │              │  └─────────────────┘  │ │
│  │              │                        │ │
│  └──────────────┴────────────────────────┘ │
│                                             │
│  Services (Shared)                          │
│  • api.js (HTTP)                           │
│  • chatService.js                          │
│  • authService.js                          │
│  • useStore.js (State)                     │
│                                             │
└─────────────────────────────────────────────┘
```

---

## 🚀 Deployment Architecture

```
┌─────────────────────────────────────────────────┐
│         Docker Compose                          │
├─────────────────────────────────────────────────┤
│                                                  │
│  ┌──────────────────┐  ┌──────────────────────┐│
│  │  Backend Service │  │  Frontend Service   ││
│  │  (FastAPI)       │  │  (React/Vite)       ││
│  │                  │  │                      ││
│  │  Port: 8000      │  │  Port: 5173 / 80   ││
│  │  Python 3.10     │  │  Node 18            ││
│  │  Requirements    │  │  npm packages       ││
│  │                  │  │                      ││
│  │  Volumes:        │  │  Volumes:           ││
│  │  • chroma_db     │  │  • node_modules     ││
│  │  • rag_chatbot.db│  │  • dist (built app) ││
│  │  • .env          │  │                      ││
│  │                  │  │                      ││
│  └──────────────────┘  └──────────────────────┘│
│         ↑                      ↑                │
│         └──────────────────────┘                │
│              Shared Network                     │
└─────────────────────────────────────────────────┘
```

---

## 📈 Scaling Strategy

```
Current (Development)
├─ Single SQLite database
├─ Single ChromaDB instance
└─ Single FastAPI server

Production (Suggested)
├─ PostgreSQL (replaces SQLite)
├─ Vector DB cluster (Pinecone/Weaviate)
├─ FastAPI instances (load balanced)
├─ Redis (caching)
├─ CDN (static assets)
└─ Monitoring (ELK stack)
```

---

## 🔑 Key Technology Choices

```
Frontend:
  React      → Flexible UI library
  Vite       → Fast build tool
  Tailwind   → Utility CSS
  Axios      → HTTP client

Backend:
  FastAPI    → Modern Python framework
  LangChain  → RAG orchestration
  ChromaDB   → Vector database
  SQLite     → Simple persistence

AI:
  OpenAI API → State-of-the-art LLM
  Embeddings → Text-to-vector conversion

Infrastructure:
  Docker     → Containerization
  Docker Compose → Orchestration
```

---

## ✅ System Capabilities

| Capability | Status | Details |
|-----------|--------|---------|
| User Authentication | ✅ Ready | JWT tokens, role-based access |
| Document Upload | ✅ Ready | PDF, DOCX, TXT, XLS support |
| Vector Search | ✅ Ready | Semantic similarity in ChromaDB |
| RAG Generation | ✅ Ready | OpenAI GPT-4o-mini responses |
| Chat History | ✅ Ready | SQLite persistence |
| Admin Dashboard | ✅ Ready | Stats, management, analytics |
| Source Citations | ✅ Ready | Document references in responses |
| Error Handling | ✅ Ready | Frontend and backend validation |
| CORS Support | ✅ Ready | Cross-origin requests allowed |
| Docker Ready | ✅ Ready | Containerized deployment |

---

**Your RAG Chatbot is fully architected and ready to scale! 🚀**
