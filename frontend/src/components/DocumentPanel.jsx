import React, { useState } from 'react';
import { DocumentCard } from './DocumentCard';

export function DocumentPanel({ documents = [], onUpload, onDelete, isLoading = false }) {
  const [isDragging, setIsDragging] = useState(false);
  const [selectedFile, setSelectedFile] = useState(null);

  const handleDragOver = (e) => {
    e.preventDefault();
    setIsDragging(true);
  };

  const handleDragLeave = () => {
    setIsDragging(false);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setIsDragging(false);
    const files = e.dataTransfer.files;
    if (files.length > 0) {
      handleFileSelect(files[0]);
    }
  };

  const handleFileSelect = (file) => {
    if (file) {
      setSelectedFile(file);
      onUpload(file);
    }
  };

  const handleFileInputChange = (e) => {
    const file = e.target.files?.[0];
    if (file) {
      handleFileSelect(file);
    }
  };

  return (
    <aside className="w-full md:w-80 bg-gray-100 border-r border-gray-300 p-4 flex flex-col overflow-y-auto">
      <h2 className="text-xl font-bold mb-4 text-gray-800">📁 Documents</h2>

      {/* Upload Area */}
      <div
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
        className={`border-2 border-dashed rounded-lg p-4 mb-4 text-center transition ${
          isDragging
            ? 'border-blue-500 bg-blue-50'
            : 'border-gray-400 bg-white hover:border-blue-400'
        }`}
      >
        <input
          type="file"
          id="file-input"
          onChange={handleFileInputChange}
          disabled={isLoading}
          accept=".pdf,.txt,.docx,.doc"
          className="hidden"
        />
        <label
          htmlFor="file-input"
          className="cursor-pointer block"
        >
          <p className="text-2xl mb-2">📤</p>
          <p className="text-sm font-semibold text-gray-700">
            {isLoading ? '🔄 Uploading...' : 'Drag & drop'}
          </p>
          <p className="text-xs text-gray-500">or click to select</p>
          <p className="text-xs text-gray-400 mt-1">
            PDF, TXT, DOCX (max 50MB)
          </p>
        </label>
      </div>

      {/* Documents List */}
      <div className="flex-1 min-h-0">
        {documents && documents.length > 0 ? (
          <div className="space-y-2">
            <p className="text-sm font-semibold text-gray-600 mb-3">
              {documents.length} document{documents.length !== 1 ? 's' : ''} indexed
            </p>
            <div className="space-y-2 overflow-y-auto max-h-[calc(100vh-400px)]">
              {documents.map((doc) => (
                <DocumentCard
                  key={doc.id}
                  document={doc}
                  onDelete={() => onDelete(doc.id)}
                />
              ))}
            </div>
          </div>
        ) : (
          <p className="text-sm text-gray-500 text-center py-8">
            📭 No documents yet. Upload one to get started!
          </p>
        )}
      </div>
    </aside>
  );
}
