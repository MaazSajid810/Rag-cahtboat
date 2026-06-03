import React, { useState, useEffect } from 'react';
import { Navbar } from '../components/Navbar';
import { ChatWindow } from '../components/ChatWindow';
import { ChatInput } from '../components/ChatInput';
import { DocumentPanel } from '../components/DocumentPanel';
import { SourceCitation } from '../components/SourceCitation';
import { useStore } from '../store/useStore';
import api from '../services/api';

export function ChatPage() {
  const [documents, setDocuments] = useState([]);
  const [messages, setMessages] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');
  const [conversations, setConversations] = useState([]);
  const [currentConversation, setCurrentConversation] = useState('default');
  const [showConversationList, setShowConversationList] = useState(false);
  
  const username = localStorage.getItem('username') || 'User';
  const userType = localStorage.getItem('user_type') || 'user';

  // Load documents and conversations on mount
  useEffect(() => {
    loadDocuments();
    loadConversationHistory();
  }, []);

  const loadDocuments = async () => {
    try {
      const token = localStorage.getItem('token');
      const response = await api.get('/api/documents', {
        headers: { Authorization: `Bearer ${token}` },
      });
      setDocuments(response.data.documents || []);
    } catch (err) {
      console.error('Failed to load documents:', err);
    }
  };

  const loadConversationHistory = async () => {
    try {
      const token = localStorage.getItem('token');
      const response = await api.get('/api/chat-history', {
        headers: { Authorization: `Bearer ${token}` },
      });
      
      // Group messages by conversation_id
      const convs = {};
      if (response.data.messages && Array.isArray(response.data.messages)) {
        response.data.messages.forEach((msg) => {
          const convId = msg.conversation_id || 'default';
          if (!convs[convId]) {
            convs[convId] = {
              id: convId,
              messages: [],
              timestamp: msg.timestamp
            };
          }
          convs[convId].messages.push(msg);
        });
      }
      
      setConversations(Object.values(convs));
    } catch (err) {
      console.error('Failed to load conversations:', err);
    }
  };

  const loadConversation = async (convId) => {
    try {
      const token = localStorage.getItem('token');
      const response = await api.get(`/api/chat-history`, {
        headers: { Authorization: `Bearer ${token}` },
      });
      
      // Filter messages for this conversation
      const filteredMessages = (response.data.messages || []).filter(
        msg => (msg.conversation_id || 'default') === convId
      ).map(msg => ({
        role: msg.role,
        content: msg.content,
        sources: msg.sources ? JSON.parse(msg.sources) : []
      }));
      
      setCurrentConversation(convId);
      setMessages(filteredMessages);
      setShowConversationList(false);
    } catch (err) {
      console.error('Failed to load conversation:', err);
    }
  };

  const startNewConversation = () => {
    const newConvId = `conv-${Date.now()}`;
    setCurrentConversation(newConvId);
    setMessages([]);
    setShowConversationList(false);
  };

  const handleSendMessage = async (message) => {
    setError('');
    const userMessage = { role: 'user', content: message };
    setMessages((prev) => [...prev, userMessage]);
    setIsLoading(true);

    try {
      const token = localStorage.getItem('token');
      const response = await api.post('/api/chat', {
        message,
        conversation_id: currentConversation,
        use_documents: true,
        top_k: 5,
      }, {
        headers: { Authorization: `Bearer ${token}` },
      });

      const aiMessage = {
        role: 'assistant',
        content: response.data.message.content,
        sources: response.data.sources || [],
      };
      setMessages((prev) => [...prev, aiMessage]);
      
      // Reload conversations to update list
      loadConversationHistory();
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to send message');
      console.error('Chat error:', err);
    } finally {
      setIsLoading(false);
    }
  };

  const handleUploadDocument = async (file) => {
    try {
      const formData = new FormData();
      formData.append('file', file);
      const token = localStorage.getItem('token');

      const response = await api.post('/api/upload', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
          Authorization: `Bearer ${token}`,
        },
      });

      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          content: `✅ Document "${file.name}" uploaded successfully and indexed! You can now ask questions about it.`,
        },
      ]);
      await loadDocuments();
    } catch (err) {
      setError(err.response?.data?.detail || 'Upload failed');
      console.error('Upload error:', err);
    }
  };

  const handleDeleteDocument = async (docId) => {
    try {
      const token = localStorage.getItem('token');
      await api.delete(`/api/documents/${docId}`, {
        headers: { Authorization: `Bearer ${token}` },
      });
      await loadDocuments();
      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          content: '✅ Document deleted successfully.',
        },
      ]);
    } catch (err) {
      setError(err.response?.data?.detail || 'Delete failed');
      console.error('Delete error:', err);
    }
  };

  return (
    <div className="flex flex-col h-screen bg-gray-100">
      <Navbar username={username} userType={userType} />

      {/* Conversation selector */}
      <div className="bg-white border-b px-4 py-3 flex items-center gap-2">
        <button
          onClick={() => setShowConversationList(!showConversationList)}
          className="px-3 py-2 bg-blue-500 text-white rounded text-sm hover:bg-blue-600"
        >
          📋 Conversations ({conversations.length})
        </button>
        
        <button
          onClick={startNewConversation}
          className="px-3 py-2 bg-green-500 text-white rounded text-sm hover:bg-green-600"
        >
          ➕ New Chat
        </button>

        <span className="text-sm text-gray-600 ml-auto">
          Current: {currentConversation === 'default' ? 'Default' : currentConversation.substring(5, 10)}
        </span>
      </div>

      {/* Conversation list dropdown */}
      {showConversationList && conversations.length > 0 && (
        <div className="bg-gray-50 border-b max-h-32 overflow-y-auto">
          <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-2 p-3">
            {conversations.map((conv) => (
              <button
                key={conv.id}
                onClick={() => loadConversation(conv.id)}
                className={`p-2 rounded text-left text-sm ${
                  currentConversation === conv.id
                    ? 'bg-blue-500 text-white'
                    : 'bg-white border border-gray-300 hover:bg-gray-100'
                }`}
              >
                <div className="font-semibold truncate">
                  {conv.id === 'default' ? '📌 Default' : `💬 ${conv.id.substring(5, 10)}`}
                </div>
                <div className="text-xs opacity-70">
                  {conv.messages.length} messages
                </div>
              </button>
            ))}
          </div>
        </div>
      )}

      <div className="flex flex-1 gap-0 overflow-hidden">
        <DocumentPanel
          documents={documents}
          onUpload={handleUploadDocument}
          onDelete={handleDeleteDocument}
          isLoading={isLoading}
        />

        <div className="flex-1 flex flex-col overflow-hidden">
          <ChatWindow messages={messages} isLoading={isLoading} />

          {error && (
            <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-2 text-sm">
              ❌ {error}
            </div>
          )}

          {messages.length > 0 && messages[messages.length - 1]?.sources && (
            <div className="px-4 py-2 bg-white border-t">
              <SourceCitation sources={messages[messages.length - 1].sources} />
            </div>
          )}

          <ChatInput
            onSendMessage={handleSendMessage}
            isLoading={isLoading}
            disabled={documents.length === 0}
          />
        </div>
      </div>
    </div>
  );
}
