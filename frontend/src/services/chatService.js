import api from './api';

export const chatService = {
  async sendMessage(message, conversationId = null, useDocuments = true, topK = 5) {
    const response = await api.post('/api/chat', {
      message,
      conversation_id: conversationId,
      use_documents: useDocuments,
      top_k: topK,
    });
    return response.data;
  },

  async uploadDocument(file) {
    const formData = new FormData();
    formData.append('file', file);
    const response = await api.post('/api/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
    return response.data;
  },

  async getDocuments() {
    const response = await api.get('/api/documents');
    return response.data;
  },

  async deleteDocument(documentId) {
    const response = await api.delete(`/api/documents/${documentId}`);
    return response.data;
  },

  async searchDocuments(query, topK = 5) {
    const response = await api.post('/api/search', {
      query,
      top_k: topK,
    });
    return response.data;
  },

  async getChatHistory(conversationId) {
    const response = await api.get(`/api/chat-history/${conversationId}`);
    return response.data;
  },

  async getAllConversations() {
    const response = await api.get('/api/chat-history');
    return response.data;
  },

  async deleteConversation(conversationId) {
    const response = await api.delete(`/api/chat-history/${conversationId}`);
    return response.data;
  },

  async getHealth() {
    const response = await api.get('/api/health');
    return response.data;
  },
};

export default chatService;
