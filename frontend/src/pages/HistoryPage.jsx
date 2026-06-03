import React, { useState, useEffect } from 'react';
import { Navbar } from '../components/Navbar';
import api from '../services/api';

export function HistoryPage() {
  const [conversations, setConversations] = useState([]);
  const [selectedConversation, setSelectedConversation] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');
  const [searchQuery, setSearchQuery] = useState('');
  const username = localStorage.getItem('username') || 'User';

  useEffect(() => {
    loadHistories();
  }, []);

  const loadHistories = async () => {
    setIsLoading(true);
    try {
      const token = localStorage.getItem('token');
      const response = await api.get('/api/chat-history', {
        headers: { Authorization: `Bearer ${token}` },
      });
      setConversations(response.data.conversations || []);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to load history');
    } finally {
      setIsLoading(false);
    }
  };

  const deleteConversation = async (conversationId) => {
    if (!window.confirm('Delete this conversation?')) return;

    try {
      const token = localStorage.getItem('token');
      await api.delete(`/api/chat-history/${conversationId}`, {
        headers: { Authorization: `Bearer ${token}` },
      });
      await loadHistories();
      setSelectedConversation(null);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to delete conversation');
    }
  };

  const filteredConversations = conversations.filter((conv) => {
    if (!searchQuery.trim()) return true;
    const query = searchQuery.toLowerCase();
    return conv.messages?.some((msg) =>
      msg.content.toLowerCase().includes(query)
    );
  });

  const exportToCSV = () => {
    if (selectedConversation?.messages.length === 0) {
      alert('No messages to export');
      return;
    }

    const rows = [['Role', 'Content', 'Sources', 'Timestamp']];
    selectedConversation?.messages.forEach((msg) => {
      const sources = msg.sources?.map(s => `${s.document || 'N/A'} (Page ${s.page || 'N/A'})`).join('; ') || 'None';
      rows.push([
        msg.role.toUpperCase(),
        msg.content.replace(/"/g, '""'),
        sources,
        msg.timestamp || new Date().toISOString(),
      ]);
    });

    const csv = rows.map((row) => row.map((cell) => `"${cell}"`).join(',')).join('\n');
    const blob = new Blob([csv], { type: 'text/csv' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `chat-history-${new Date().toISOString().split('T')[0]}.csv`;
    a.click();
    window.URL.revokeObjectURL(url);
  };

  return (
    <div className="flex flex-col h-screen bg-gray-100">
      <Navbar username={username} userType={localStorage.getItem('user_type')} />

      <div className="flex-1 overflow-hidden flex flex-col md:flex-row">
        {/* Conversations List */}
        <div className="w-full md:w-96 bg-white border-r border-gray-200 flex flex-col">
          <div className="p-4 border-b border-gray-200">
            <h2 className="text-xl font-bold mb-4 text-gray-800">📜 Chat History</h2>
            <input
              type="text"
              placeholder="🔍 Search conversations..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg text-black text-sm font-bold focus:outline-none focus:border-blue-500"
            />
          </div>
          <div className="flex-1 overflow-y-auto">
            {isLoading ? (
              <p className="text-gray-500 p-4">Loading...</p>
            ) : filteredConversations.length === 0 ? (
              <p className="text-gray-500 p-4">
                {searchQuery ? 'No conversations found' : 'No conversations yet'}
              </p>
            ) : (
              <div className="space-y-2 p-4">
                {filteredConversations.map((conv) => (
                  <div
                    key={conv.conversation_id}
                    className={`p-3 rounded-lg cursor-pointer border transition ${
                      selectedConversation?.conversation_id === conv.conversation_id
                        ? 'bg-blue-100 border-blue-400'
                        : 'bg-gray-50 border-gray-200 hover:border-gray-300'
                    }`}
                    onClick={() => setSelectedConversation(conv)}
                  >
                    <p className="font-semibold text-sm text-gray-800 truncate">
                      {conv.messages[0]?.content.substring(0, 40) || 'Empty'}...
                    </p>
                    <p className="text-xs text-gray-500 mt-1">
                      📅 {new Date(conv.created_at).toLocaleDateString()}
                    </p>
                    <p className="text-xs text-gray-400">
                      💬 {conv.message_count || 0} messages
                    </p>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>

        {/* Conversation Details */}
        <div className="flex-1 overflow-y-auto p-6 bg-gray-50">
          {selectedConversation ? (
            <div className="max-w-3xl mx-auto">
              <div className="bg-white rounded-lg shadow-md p-6 mb-6">
                <div className="flex items-center justify-between mb-4">
                  <div>
                    <h3 className="text-2xl font-bold text-gray-800">
                      💬 Conversation Details
                    </h3>
                    <p className="text-sm text-gray-500 mt-1">
                      📅 {new Date(selectedConversation.created_at).toLocaleString()}
                    </p>
                    <p className="text-sm text-gray-600 mt-1">
                      📊 Total Messages: <span className="font-semibold">{selectedConversation.message_count || 0}</span>
                    </p>
                  </div>
                  <div className="flex gap-2">
                    <button
                      onClick={exportToCSV}
                      className="px-4 py-2 bg-green-600 text-white rounded hover:bg-green-700 font-semibold text-sm"
                    >
                      📥 Export CSV
                    </button>
                    <button
                      onClick={() => deleteConversation(selectedConversation.conversation_id)}
                      className="px-4 py-2 bg-red-600 text-white rounded hover:bg-red-700 font-semibold text-sm"
                    >
                      ❌ Delete
                    </button>
                  </div>
                </div>
              </div>

              <div className="space-y-4">
                {selectedConversation.messages?.map((msg, idx) => (
                  <div
                    key={idx}
                    className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
                  >
                    <div
                      className={`max-w-xs lg:max-w-md xl:max-w-lg px-4 py-3 rounded-lg ${
                        msg.role === 'user'
                          ? 'bg-blue-500 text-white rounded-br-none'
                          : 'bg-gray-300 text-gray-800 rounded-bl-none'
                      }`}
                    >
                      <p className="text-sm leading-relaxed">{msg.content}</p>
                      
                      {msg.sources && msg.sources.length > 0 && (
                        <div className="mt-3 pt-3 border-t border-opacity-50 border-current text-xs opacity-90">
                          <p className="font-semibold mb-1">📄 Sources Used:</p>
                          {msg.sources.map((source, sidx) => (
                            <p key={sidx} className="leading-relaxed">
                              {source.document || 'Unknown'} {source.page ? `— Page ${source.page}` : ''}
                            </p>
                          ))}
                        </div>
                      )}
                      
                      {msg.timestamp && (
                        <p className="text-xs opacity-75 mt-2">
                          {new Date(msg.timestamp).toLocaleTimeString()}
                        </p>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          ) : (
            <div className="flex items-center justify-center h-full text-gray-400">
              <p className="text-lg">👈 Select a conversation to view details</p>
            </div>
          )}
        </div>
      </div>

      {error && (
        <div className="bg-red-100 border border-red-400 text-red-700 p-4">
          ❌ {error}
        </div>
      )}
    </div>
  );
}
