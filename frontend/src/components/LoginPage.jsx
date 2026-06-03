import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../services/api';

export function LoginPage() {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [isAdmin, setIsAdmin] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setIsLoading(true);
    setError('');

    try {
      const response = await api.post('/api/login', {
        username: isAdmin ? 'admin' : username,
        password,
      });

      if (response.status === 200) {
        const data = response.data;
        localStorage.setItem('token', data.token);
        localStorage.setItem('user_type', data.user_type);
        localStorage.setItem('username', data.username);

        navigate(isAdmin ? '/admin' : '/chat');
      }
    } catch (err) {
      setError(err.response?.data?.detail || 'Login failed');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-100">
      <div className="bg-white p-8 rounded-lg shadow-lg max-w-md w-full">
        <h1 className="text-3xl font-bold text-center mb-8 text-gray-800">
          🤖 RAG Chatbot
        </h1>

        <form onSubmit={handleSubmit} className="space-y-4">
          {/* Role Selection */}
          <div className="flex gap-4 mb-6">
            <label className="flex items-center gap-2 cursor-pointer">
              <input
                type="radio"
                name="role"
                checked={!isAdmin}
                onChange={() => setIsAdmin(false)}
                className="w-4 h-4"
              />
              <span className="text-sm">👤 Regular User</span>
            </label>
            <label className="flex items-center gap-2 cursor-pointer">
              <input
                type="radio"
                name="role"
                checked={isAdmin}
                onChange={() => setIsAdmin(true)}
                className="w-4 h-4"
              />
              <span className="text-sm">👨‍💼 Admin</span>
            </label>
          </div>

          {/* Username Input (only for users) */}
          {!isAdmin && (
            <div>
              <label className="block text-sm font-semibold mb-2 text-gray-700">
                Username
              </label>
              <input
                type="text"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                placeholder="user"
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
          )}

          {/* Password Input */}
          <div>
            <label className="block text-sm font-semibold mb-2 text-gray-700">
              Password
            </label>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="••••••••"
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>

          {/* Error Message */}
          {error && (
            <div className="p-3 bg-red-100 border border-red-400 text-red-700 rounded text-sm">
              ❌ {error}
            </div>
          )}

          {/* Submit Button */}
          <button
            type="submit"
            disabled={isLoading}
            className="w-full py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 disabled:bg-gray-400 transition font-semibold"
          >
            {isLoading ? '🔄 Logging in...' : '🔐 Login'}
          </button>

          {/* Forgot Password Link */}
          <div className="text-center mt-4">
            <button
              type="button"
              onClick={() => window.location.href = '/forgot-password'}
              className="text-blue-500 hover:text-blue-700 text-sm font-semibold"
            >
              🔑 Forgot Password?
            </button>
          </div>
        </form>

        <p className="text-xs text-gray-500 text-center mt-6">
          Demo Credentials:
          <br />
          👨‍💼 Admin: <b>admin</b> / <b>admin123</b>
          <br />
          👤 User: <b>user</b> / <b>user123</b>
        </p>
      </div>
    </div>
  );
}
