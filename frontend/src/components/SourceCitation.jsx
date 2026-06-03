import React from 'react';

export function SourceCitation({ sources = [] }) {
  if (!sources || sources.length === 0) {
    return null;
  }

  return (
    <div className="mt-4 p-3 bg-blue-50 border border-blue-200 rounded-lg">
      <p className="text-sm font-semibold text-blue-900 mb-2">📚 Sources Used:</p>
      <ul className="space-y-1">
        {sources.map((source, idx) => (
          <li key={idx} className="text-sm text-blue-800 flex items-center gap-2">
            <span>📄</span>
            <span>
              {source.document}
              {source.page && <span> — Page {source.page}</span>}
              {source.relevance_score && (
                <span className="text-xs opacity-75">
                  {' '}(relevance: {(source.relevance_score * 100).toFixed(0)}%)
                </span>
              )}
            </span>
          </li>
        ))}
      </ul>
    </div>
  );
}
