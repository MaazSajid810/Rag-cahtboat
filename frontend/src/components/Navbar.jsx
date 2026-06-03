import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { ChangePasswordModal } from './ChangePasswordModal';

export function Navbar({ username, userType, onLogout }) {
  const navigate = useNavigate();
  const [showChangePassword, setShowChangePassword] = useState(false);

  const handleLogout = () => {
    localStorage.removeItem('token');
    localStorage.removeItem('user_type');
    localStorage.removeItem('username');
    onLogout?.();
    navigate('/login');
  };

  return (
    <>
      <nav className="bg-gray-800 text-white p-4">
        <div className="max-w-7xl mx-auto flex items-center justify-between">
          <div className="flex items-center gap-4">
            <h1 className="text-2xl font-bold">🤖 RAG Chatbot</h1>
            <div className="hidden md:flex gap-4 ml-8">
              <a
                href="/chat"
                className="hover:text-blue-400 transition text-sm"
              >
                💬 Chat
              </a>
              {userType === 'admin' && (
                <>
                  <a
                    href="/admin"
                    className="hover:text-blue-400 transition text-sm"
                  >
                    ⚙️ Admin
                  </a>
                  <a
                    href="/history"
                    className="hover:text-blue-400 transition text-sm"
                  >
                    📜 History
                  </a>
                </>
              )}
            </div>
          </div>

          <div className="flex items-center gap-4">
            <span className="text-sm">
              {userType === 'admin' ? '👨‍💼' : '👤'} {username}
            </span>
            <button
              onClick={() => setShowChangePassword(true)}
              className="px-3 py-2 bg-blue-600 hover:bg-blue-700 rounded transition text-sm"
              title="Change Password"
            >
              🔐
            </button>
            <button
              onClick={handleLogout}
              className="px-4 py-2 bg-red-600 hover:bg-red-700 rounded transition text-sm"
            >
              🚪 Logout
            </button>
          </div>
        </div>
      </nav>

      <ChangePasswordModal
        isOpen={showChangePassword}
        onClose={() => setShowChangePassword(false)}
        username={username}
      />
    </>
  );
}
