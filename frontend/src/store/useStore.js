import { create } from 'zustand';

export const useStore = create((set, get) => ({
  // Auth state
  token: localStorage.getItem('token') || null,
  username: localStorage.getItem('username') || null,
  userType: localStorage.getItem('user_type') || null,

  // Chat state
  messages: [],
  conversations: [],
  currentConversationId: null,
  isLoading: false,
  error: null,

  // Documents state
  documents: [],
  selectedDocuments: [],

  // Setters for auth
  setAuth: (token, username, userType) => {
    localStorage.setItem('token', token);
    localStorage.setItem('username', username);
    localStorage.setItem('user_type', userType);
    set({ token, username, userType });
  },

  logout: () => {
    localStorage.removeItem('token');
    localStorage.removeItem('username');
    localStorage.removeItem('user_type');
    set({
      token: null,
      username: null,
      userType: null,
      messages: [],
      conversations: [],
    });
  },

  // Setters for messages
  addMessage: (message) => {
    set((state) => ({
      messages: [...state.messages, message],
    }));
  },

  setMessages: (messages) => {
    set({ messages });
  },

  clearMessages: () => {
    set({ messages: [] });
  },

  // Setters for conversations
  setConversations: (conversations) => {
    set({ conversations });
  },

  setCurrentConversation: (conversationId) => {
    set({ currentConversationId: conversationId });
  },

  // Setters for documents
  setDocuments: (documents) => {
    set({ documents });
  },

  addDocument: (document) => {
    set((state) => ({
      documents: [...state.documents, document],
    }));
  },

  removeDocument: (documentId) => {
    set((state) => ({
      documents: state.documents.filter((doc) => doc.id !== documentId),
    }));
  },

  toggleDocumentSelection: (documentId) => {
    set((state) => {
      const isSelected = state.selectedDocuments.includes(documentId);
      return {
        selectedDocuments: isSelected
          ? state.selectedDocuments.filter((id) => id !== documentId)
          : [...state.selectedDocuments, documentId],
      };
    });
  },

  // UI state
  setLoading: (isLoading) => {
    set({ isLoading });
  },

  setError: (error) => {
    set({ error });
  },

  clearError: () => {
    set({ error: null });
  },
}));
