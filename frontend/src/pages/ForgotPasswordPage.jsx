import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../services/api';

export default function ForgotPasswordPage() {
  const navigate = useNavigate();
  const [step, setStep] = useState(1); // 1: Enter username, 2: Reset password
  const [username, setUsername] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [adminToken, setAdminToken] = useState('');
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleProceed = async (e) => {
    e.preventDefault();
    setError('');
    setMessage('');
    setLoading(true);

    try {
      // Verify user exists (by attempting to get user info)
      // For now, we just proceed to password reset
      setStep(2);
    } catch (err) {
      setError('User not found');
    } finally {
      setLoading(false);
    }
  };

  const handleResetPassword = async (e) => {
    e.preventDefault();
    setError('');
    setMessage('');

    if (!adminToken.trim()) {
      setError('Admin token is required');
      return;
    }

    if (newPassword.length < 6) {
      setError('New password must be at least 6 characters');
      return;
    }

    setLoading(true);

    try {
      const response = await api.post('/forgot-password', {
        username,
        new_password: newPassword,
        admin_token: adminToken
      });

      setMessage(response.data.message || '✅ Password reset successfully!');
      
      setTimeout(() => {
        navigate('/login');
      }, 2000);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to reset password');
      setStep(1);
      setAdminToken('');
      setNewPassword('');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-100">
      <div className="bg-white p-8 rounded-lg shadow-lg max-w-md w-full">
        <h1 className="text-3xl font-bold text-center mb-8 text-gray-800">
          🔑 Reset Password
        </h1>

        {/* Step 1: Enter Username */}
        {step === 1 && (
          <form onSubmit={handleProceed}>
            <div className="mb-4">
              <label className="block text-sm font-semibold mb-2 text-gray-700">
                Username:
              </label>
              <input
                type="text"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                placeholder="Enter your username"
                required
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>

            <button
              type="submit"
              disabled={loading}
              className="w-full py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 disabled:bg-gray-400 transition font-semibold"
            >
              {loading ? 'Checking...' : 'Proceed'}
            </button>

            <div className="mt-4 text-center">
              <button
                type="button"
                onClick={() => navigate('/login')}
                className="text-blue-500 hover:text-blue-700 text-sm font-semibold"
              >
                Back to Login
              </button>
            </div>
          </form>
        )}

        {/* Step 2: Reset Password with Admin Token */}
        {step === 2 && (
          <form onSubmit={handleResetPassword}>
            <p className="mb-4 text-sm text-gray-600">
              📝 Username: <strong>{username}</strong>
            </p>

            <div className="mb-4">
              <label className="block text-sm font-semibold mb-2 text-gray-700">
                New Password:
              </label>
              <input
                type="password"
                value={newPassword}
                onChange={(e) => setNewPassword(e.target.value)}
                placeholder="Enter new password"
                required
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
              <small className="text-gray-500">At least 6 characters</small>
            </div>

            <div className="mb-6">
              <label className="block text-sm font-semibold mb-2 text-gray-700">
                Admin Token:
              </label>
              <input
                type="password"
                value={adminToken}
                onChange={(e) => setAdminToken(e.target.value)}
                placeholder="Ask your admin for their login token"
                required
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
              <small className="text-gray-500">Get this from your admin</small>
            </div>

            <button
              type="submit"
              disabled={loading}
              className="w-full py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 disabled:bg-gray-400 transition font-semibold"
            >
              {loading ? 'Resetting...' : 'Reset Password'}
            </button>

            <div className="mt-4 text-center">
              <button
                type="button"
                onClick={() => {
                  setStep(1);
                  setNewPassword('');
                  setAdminToken('');
                }}
                className="text-blue-500 hover:text-blue-700 text-sm font-semibold"
              >
                Back
              </button>
            </div>
          </form>
        )}

        {/* Messages */}
        {error && (
          <div className="mt-4 p-3 bg-red-100 border border-red-400 text-red-700 rounded text-sm">
            ❌ {error}
          </div>
        )}
        {message && (
          <div className="mt-4 p-3 bg-green-100 border border-green-400 text-green-700 rounded text-sm">
            {message}
          </div>
        )}
      </div>
    </div>
  );
}
