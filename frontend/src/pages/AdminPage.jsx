import React, { useState, useEffect } from 'react';
import { Navbar } from '../components/Navbar';
import { DocumentPanel } from '../components/DocumentPanel';
import api from '../services/api';

export function AdminPage() {
  const [documents, setDocuments] = useState([]);
  const [selectedDocs, setSelectedDocs] = useState(new Set());
  const [isLoading, setIsLoading] = useState(false);
  const [stats, setStats] = useState({});
  const [error, setError] = useState('');
  const username = localStorage.getItem('username') || 'Admin';

  useEffect(() => {
    loadData();
    const interval = setInterval(loadData, 5000); // Refresh every 5 seconds
    return () => clearInterval(interval);
  }, []);

  const loadData = async () => {
    try {
      const token = localStorage.getItem('token');
      const [docsRes, healthRes] = await Promise.all([
        api.get('/api/documents', {
          headers: { Authorization: `Bearer ${token}` },
        }),
        api.get('/api/health', {
          headers: { Authorization: `Bearer ${token}` },
        }),
      ]);

      setDocuments(docsRes.data.documents || []);
      setStats(healthRes.data || {});
    } catch (err) {
      setError(err.message);
    }
  };

  const handleUploadDocument = async (file) => {
    setIsLoading(true);
    try {
      const formData = new FormData();
      formData.append('file', file);
      const token = localStorage.getItem('token');

      await api.post('/api/upload', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
          Authorization: `Bearer ${token}`,
        },
      });

      await loadData();
    } catch (err) {
      setError(err.response?.data?.detail || 'Upload failed');
    } finally {
      setIsLoading(false);
    }
  };

  const handleDeleteDocument = async (filename) => {
    if (!window.confirm('Are you sure you want to delete this document?')) return;
    try {
      const token = localStorage.getItem('token');
      await api.delete(`/api/documents/${filename}`, {
        headers: { Authorization: `Bearer ${token}` },
      });
      await loadData();
      setError('');
    } catch (err) {
      setError(err.response?.data?.detail || 'Delete failed');
    }
  };

  const handleToggleSelect = (filename) => {
    const newSelected = new Set(selectedDocs);
    if (newSelected.has(filename)) {
      newSelected.delete(filename);
    } else {
      newSelected.add(filename);
    }
    setSelectedDocs(newSelected);
  };

  const handleSelectAll = () => {
    if (selectedDocs.size === documents.length) {
      setSelectedDocs(new Set());
    } else {
      setSelectedDocs(new Set(documents.map(doc => doc.filename)));
    }
  };

  const handleDeleteMultiple = async () => {
    if (selectedDocs.size === 0) return;
    const count = selectedDocs.size;
    if (!window.confirm(`Are you sure you want to delete ${count} document(s)?`)) return;

    setIsLoading(true);
    let successCount = 0;
    let errorCount = 0;

    try {
      const token = localStorage.getItem('token');
      for (const filename of selectedDocs) {
        try {
          await api.delete(`/api/documents/${filename}`, {
            headers: { Authorization: `Bearer ${token}` },
          });
          successCount++;
        } catch (err) {
          errorCount++;
        }
      }

      if (successCount > 0) {
        setError(`✅ Deleted ${successCount} document(s)`);
        await loadData();
        setSelectedDocs(new Set());
      }
      if (errorCount > 0) {
        setError(`⚠️ Failed to delete ${errorCount} document(s)`);
      }
    } catch (err) {
      setError('Bulk delete failed');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="flex flex-col h-screen bg-gray-100">
      <Navbar username={username} userType="admin" />

      <div className="flex-1 overflow-y-auto p-6">
        <div className="max-w-6xl mx-auto">
          {/* Page Title */}
          <h1 className="text-4xl font-bold mb-8 text-gray-800">⚙️ Admin Dashboard</h1>

          {/* Stats Section */}
          {Object.keys(stats).length > 0 && (
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
              <div className="bg-white rounded-lg shadow p-6">
                <p className="text-gray-600 text-sm">📚 Documents Indexed</p>
                <p className="text-3xl font-bold text-blue-600">
                  {stats.documents_indexed || 0}
                </p>
              </div>
              <div className="bg-white rounded-lg shadow p-6">
                <p className="text-gray-600 text-sm">💬 Chat Messages</p>
                <p className="text-3xl font-bold text-green-600">
                  {stats.chat_messages_stored || 0}
                </p>
              </div>
              <div className="bg-white rounded-lg shadow p-6">
                <p className="text-gray-600 text-sm">🔧 API Status</p>
                <p className="text-3xl font-bold text-gray-600">
                  {stats.status === 'ok' ? '✅ OK' : '❌ Error'}
                </p>
              </div>
            </div>
          )}

          {error && (
            <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded mb-6">
              ❌ {error}
            </div>
          )}

          {/* Upload Section */}
          <div className="bg-white rounded-lg shadow p-6 mb-8">
            <h3 className="text-xl font-bold mb-4 text-gray-800">📤 Upload Documents</h3>
            <DocumentPanel
              documents={documents}
              onUpload={handleUploadDocument}
              onDelete={handleDeleteDocument}
              isLoading={isLoading}
            />
          </div>

          {/* Documents Section with Multi-Select */}
          <div className="bg-white rounded-lg shadow p-6">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-xl font-bold text-gray-800">
                📚 Indexed Documents ({documents.length})
              </h3>
              {selectedDocs.size > 0 && (
                <div className="flex items-center gap-3">
                  <span className="text-sm text-gray-600 font-semibold">
                    {selectedDocs.size} selected
                  </span>
                  <button
                    onClick={handleDeleteMultiple}
                    disabled={isLoading}
                    className="bg-red-500 hover:bg-red-600 text-white font-semibold py-2 px-4 rounded transition disabled:opacity-50"
                  >
                    🗑️ Delete Selected
                  </button>
                </div>
              )}
            </div>

            {documents.length === 0 ? (
              <p className="text-gray-500">No documents indexed yet.</p>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead>
                    <tr className="border-b bg-gray-50">
                      <th className="text-left py-3 px-2 w-12">
                        <input
                          type="checkbox"
                          checked={selectedDocs.size === documents.length && documents.length > 0}
                          onChange={handleSelectAll}
                          className="w-4 h-4 cursor-pointer"
                          title="Select all documents"
                        />
                      </th>
                      <th className="text-left py-3 px-2">Filename</th>
                      <th className="text-left py-3 px-2">Upload Date</th>
                      <th className="text-left py-3 px-2">Chunks</th>
                      <th className="text-left py-3 px-2">Uploaded By</th>
                      <th className="text-left py-3 px-2">Action</th>
                    </tr>
                  </thead>
                  <tbody>
                    {documents.map((doc) => (
                      <tr 
                        key={doc.id} 
                        className={`border-b transition ${
                          selectedDocs.has(doc.filename) 
                            ? 'bg-blue-50' 
                            : 'hover:bg-gray-50'
                        }`}
                      >
                        <td className="py-3 px-2 w-12">
                          <input
                            type="checkbox"
                            checked={selectedDocs.has(doc.filename)}
                            onChange={() => handleToggleSelect(doc.filename)}
                            className="w-4 h-4 cursor-pointer"
                          />
                        </td>
                        <td className="py-3 px-2">📄 {doc.filename}</td>
                        <td className="py-3 px-2 text-gray-600">
                          {new Date(doc.upload_date).toLocaleDateString()}
                        </td>
                        <td className="py-3 px-2">{doc.chunk_count}</td>
                        <td className="py-3 px-2 text-gray-600 font-semibold">{doc.uploaded_by || 'admin'}</td>
                        <td className="py-3 px-2">
                          <button
                            onClick={() => handleDeleteDocument(doc.filename)}
                            className="text-red-600 hover:text-red-800 font-semibold"
                          >
                            ❌ Delete
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
