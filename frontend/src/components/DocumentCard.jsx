import React from 'react';

export function DocumentCard({ document, onDelete }) {
  const formatDate = (dateStr) => {
    try {
      return new Date(dateStr).toLocaleDateString('en-US', {
        month: 'short',
        day: 'numeric',
        year: 'numeric',
      });
    } catch {
      return dateStr;
    }
  };

  return (
    <div className="bg-white rounded-lg p-3 border border-gray-200 hover:shadow-md transition">
      <div className="flex items-start justify-between gap-2">
        <div className="flex-1 min-w-0">
          <p className="text-sm font-semibold text-gray-800 truncate">
            📄 {document.filename}
          </p>
          <p className="text-xs text-gray-500">
            {formatDate(document.upload_date)}
          </p>
          <p className="text-xs text-gray-500">
            🔹 {document.chunk_count} chunks
          </p>
        </div>
        <button
          onClick={() => onDelete(document.filename)}
          className="flex-shrink-0 p-1 text-red-500 hover:bg-red-50 rounded transition"
          title="Delete document"
        >
          ❌
        </button>
      </div>
    </div>
  );
}
