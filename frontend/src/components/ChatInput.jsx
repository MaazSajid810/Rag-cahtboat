import React, { useState } from 'react';

export function ChatInput({ onSendMessage, isLoading = false, disabled = false }) {
  const [message, setMessage] = useState('');

  const handleSubmit = (e) => {
    e.preventDefault();
    if (message.trim() && !isLoading && !disabled) {
      onSendMessage(message);
      setMessage('');
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && e.ctrlKey) {
      handleSubmit(e);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="p-4 bg-white border-t border-gray-200">
      <div className="flex gap-2">
        <input
          type="text"
          value={message}
          onChange={(e) => setMessage(e.target.value)}
          onKeyPress={handleKeyPress}
          placeholder="Ask a question about your documents... (Ctrl+Enter to send)"
          disabled={isLoading || disabled}
          className="flex-1 px-4 py-3 border-2 border-gray-400 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:bg-gray-100 bg-white text-black text-lg font-bold placeholder-gray-500"
        />
        <button
          type="submit"
          disabled={isLoading || disabled || !message.trim()}
          className="px-6 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 disabled:bg-gray-400 disabled:cursor-not-allowed transition"
        >
          {isLoading ? '⏳' : '📤'}
        </button>
      </div>
      <p className="text-xs text-gray-500 mt-2">💡 Tip: Use Ctrl+Enter to quickly send messages</p>
    </form>
  );
}
