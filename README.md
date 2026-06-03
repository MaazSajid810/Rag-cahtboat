# Advanced RAG Chatbot

> Chat with your documents. Admin uploads PDFs/Word files, users ask questions — powered by Python & OpenAI RAG.

A professional RAG (Retrieval-Augmented Generation) chatbot built with React, FastAPI, ChromaDB, and OpenAI.

## Features

- **Document Management**: Upload PDF, Word, Excel, and Text files. Documents are persisted in ChromaDB.
- **Selective Search**: Use checkboxes to select specific documents for the AI to search within.
- **Source Citations**: AI answers include source filename and page numbers.
- **Admin/User Roles**: 
  - **Admin**: Can upload documents, delete documents, bulk delete, and clear history.
  - **User**: Can chat and filter documents.
- **Chat History**: Persistent chat history stored in SQLite.
- **Conversation Management**: 🆕 Each user maintains multiple separate conversations with full history.
- **Password Management**: 🆕
  - **Change Password**: Logged-in users can change their password anytime.
  - **Forgot Password**: Users can reset forgotten passwords (requires admin approval).
  - **Per-User Security**: No shared passwords - each employee has their own secure credentials.
- **Modular Backend**: Clean separation of concerns (ingestion, embeddings, retrieval, LLM).

## Tech Stack

- **Frontend**: React, Vite, Axios, Tailwind-like Vanilla CSS.
- **Backend**: FastAPI, LangChain, ChromaDB, SQLite.
- **AI**: OpenAI GPT-4o-mini & Embeddings.

## Setup Instructions

### 1. Backend Setup

1. Navigate to the `backend` folder.
2. Create a virtual environment:
   ```bash
   python -m venv venv
   .\venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Create a `.env` file and add your `OPENAI_API_KEY`.
5. Run the server:
   ```bash
   python main.py
   ```

### 2. Frontend Setup

1. Navigate to the `frontend` folder.
2. Install dependencies:
   ```bash
   npm install
   ```
3. Run the development server:
   ```bash
   npm run dev
   ```

## Default Credentials

- **Admin**: `admin` / `admin123`
- **User**: `user` / `user123`
