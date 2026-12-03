import React, { useState, useEffect } from 'react';
import { Trash2, RefreshCw, Plus, CheckCircle, XCircle } from 'lucide-react';

interface EPGSource {
  id: number;
  name: string;
  url: string;
  enabled: boolean;
  last_import_at: string | null;
  last_import_status: string | null;
}

interface EPGManagerProps {
  onUpdate: () => void;
}

const EPGManager: React.FC<EPGManagerProps> = ({ onUpdate }) => {
  const [sources, setSources] = useState<EPGSource[]>([]);
  const [loading, setLoading] = useState<boolean>(false);
  const [newSourceName, setNewSourceName] = useState<string>('');
  const [newSourceUrl, setNewSourceUrl] = useState<string>('');
  const [isImporting, setIsImporting] = useState<boolean>(false);

  const API_BASE = "http://localhost:8005/api/epg";

  useEffect(() => {
    fetchSources();
  }, []);

  const fetchSources = async () => {
    try {
      const response = await fetch(`${API_BASE}/sources`);
      if (response.ok) {
        const data = await response.json();
        setSources(data);
      }
    } catch (err) {
      console.error("Error fetching EPG sources:", err);
    }
  };

  const handleAddSource = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newSourceName || !newSourceUrl) return;

    setLoading(true);
    try {
      const response = await fetch(`${API_BASE}/sources`, {
        method: 'POST',
        headers: { 'Content/json': 'application/json' },
        body: JSON.stringify({ name: newSourceName, url: newSourceUrl }),
      });
      if (response.ok) {
        setNewSourceName('');
        setNewSourceUrl('');
        fetchSources();
      }
    } catch (err) {
      console.error("Error adding EPG source:", err);
    } finally {
      setLoading(false);
    }
  };

  const handleDeleteSource = async (id: number) => {
    try {
      const response = await fetch(`${API_BASE}/sources/${id}`, {
        method: 'DELETE',
      });
      if (response.ok) {
        fetchSources();
      }
    } catch (err) {
      console.error("Error deleting EPG source:", err);
    }
  };

  const handleImport = async (sourceId: number) => {
    setIsImporting(true);
    try {
      const response = await fetch(`${API_BASE}/import`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ source_id: sourceId }),
      });
      if (response.ok) {
        const data = await response.json();
        alert(`Import successful! Channels updated: ${data.channels_updated}`);
        fetchSources();
      } else {
        const errorData = await response.json();
        alert(`Import failed: ${errorData.detail}`);
      }
    } catch (err) {
      console.error("Error triggering import:", err);
    } finally {
      setIsImporting(false);
    }
  };

  return (
    <div className="space-y-6 text-white">
      {/* Add New Source Form */}
      <div className="bg-gray-800 p-6 rounded-lg shadow-md">
        <h2 className="text-xl font-bold mb-4">Add New EPG Source</h2>
        <form onSubmit={handleAddSource} className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <input
            type="text"
            placeholder="Source Name (e.g., Pluto TV)"
            className="bg-gray-700 p-2 rounded text-white border border-gray-600"
            value={newSourceName}
            onChange={(e) => setNewSourceName(e.target.value)}
            required
          />
          <input
            type="url"
            placeholder="M3U/XMLTV URL"
            className="bg-gray-700 p-2 rounded text-white border border-gray-<0xC2>0"
            value={newSourceUrl}
            onChange={(e) => setNewSourceUrl(e.target.value)}
            required
          />
          <button
            type="submit"
            disabled={loading}
            className="bg-blue-600 hover:bg-blue-500 text-white font-bold py-2 px-4 rounded disabled:opacity-50 flex items-center justify-center"
          >
            <Plus size={20} className="mr-2" />
            Add Source
          </button>
        </form>
      </div>

      {/* EPG Sources List */}
      <div className="bg-gray-800 p-6 rounded-lg shadow-md">
        <h2 className="text-xl font-bold mb-4">Configured EPG Sources</h2>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-white">
            <thead>
              <tr className="border-b border-gray-700">
                <th className="p-3">Name</th>
                <th className="p-3">URL</th>
                <th className="p-3">Status</th>
                <th className="p-3">Last Import</th>
                <th className="p-3 text-right">Actions</th>
              </tr>
            </thead>
            <tbody>
              {sources.map((source) => (
                <tr key={source.id} className="border-b border-gray-700 hover:bg-gray-750 transition-colors">
                  <td className="p-3 font-medium">{source.name}</td>
                  <td className="p-3 text-gray-400 text-sm truncate max-w-xs">{source.url}</td>
                  <td className="p-3">
                    {source.last_import_status === 'success' ? (
                      <span className="flex items-center text-green-400">
                        <CheckCircle size={16} className="mr-1" /> Success
                      </span>
                    ) : source.last_import_status === 'failed' ? (
                      <span className="flex items-center text-red-400">
                        <XCircle size={16} className="mr-1" /> Failed
                      </span>
                    ) : (
                      <span className="text-gray-500">Pending</span>
                    )}
                  </td>
                  <td className="p-3 text-gray-400 text-sm">
                    {source.last_import_at || 'Never'}
                  </td>
                  <td className="p-3 text-right">
                    <div className="flex justify-end space-x-2">
                      <button
                        onClick={() => handleImport(source.id)}
                        disabled={isImporting}
                        className="p-2 bg-blue-600 hover:bg-blue-500 rounded text-white disabled:opacity-50"
                        title="Trigger Import"
                        aria-label="Trigger Import"
                      >
                        <RefreshCw size={18} className={isImporting ? "animate-spin" : ""} />
                      </button>
                      <button
                        onClick={() => handleDeleteSource(source.id)}
                        className="p-2 bg-red-600 hover:bg-red-500 rounded text-white"
                        title="Delete Source"
                        aria-label="Delete Source"
                      >
                        <Trash2 size={18} />
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          {sources.length === 0 && (
            <p className="text-center text-gray-500 py-4">No EPG sources configured.</p>
          )}
        </div>
      </div>
    </div>
  );
};

export default EPGManager;
