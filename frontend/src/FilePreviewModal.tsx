import { useState, useEffect } from 'react';
import { X, FileText, FileCode, FileJson } from 'lucide-react';
import ReactMarkdown from 'react-markdown';

interface FilePreviewModalProps {
  fileUrl: string;
  filename: string;
  onClose: () => void;
}

export default function FilePreviewModal({ fileUrl, filename, onClose }: FilePreviewModalProps) {
  const [content, setContent] = useState<string>('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchFileContent();
  }, [fileUrl]);

  const fetchFileContent = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await fetch(fileUrl);
      if (!res.ok) throw new Error('Failed to fetch file content');
      const text = await res.text();
      setContent(text);
    } catch (err: any) {
      setError(err.message || 'Error loading file');
    } finally {
      setLoading(false);
    }
  };

  const isMarkdown = filename.endsWith('.md');
  const isJson = filename.endsWith('.json');
  const isCode = filename.endsWith('.py') || filename.endsWith('.tsx') || filename.endsWith('.ts') || filename.endsWith('.js');

  const getIcon = () => {
    if (isJson) return <FileJson size={20} color="var(--secondary-color)" />;
    if (isMarkdown) return <FileText size={20} color="var(--primary-color)" />;
    if (isCode) return <FileCode size={20} color="#a855f7" />;
    return <FileText size={20} color="var(--text-muted)" />;
  };

  return (
    <div style={{
      position: 'fixed',
      inset: 0,
      backgroundColor: 'rgba(0, 0, 0, 0.7)',
      backdropFilter: 'blur(4px)',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      zIndex: 60
    }}>
      <div style={{
        background: 'var(--bg-gradient)',
        border: '1px solid var(--glass-border)',
        borderRadius: '16px',
        width: '90%',
        maxWidth: '900px',
        height: '85vh',
        display: 'flex',
        flexDirection: 'column',
        boxShadow: '0 10px 40px rgba(0, 0, 0, 0.6)'
      }}>
        <div style={{
          padding: '1.25rem 1.5rem',
          borderBottom: '1px solid var(--glass-border)',
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          background: 'var(--chat-bg)',
          borderRadius: '16px 16px 0 0'
        }}>
          <h2 style={{ fontSize: '1.2rem', fontWeight: 600, display: 'flex', alignItems: 'center', gap: '0.75rem', color: 'var(--text-main)' }}>
            {getIcon()}
            {filename.replace('code/', '')}
          </h2>
          <div style={{ display: 'flex', gap: '1rem', alignItems: 'center' }}>
            <a 
              href={fileUrl} 
              download 
              style={{
                fontSize: '0.85rem',
                color: 'var(--primary-color)',
                textDecoration: 'none',
                fontWeight: 500
              }}
            >
              Download
            </a>
            <button 
              onClick={onClose}
              style={{ color: 'var(--text-muted)', cursor: 'pointer', display: 'flex', alignItems: 'center' }}
            >
              <X size={20} />
            </button>
          </div>
        </div>
        
        <div style={{ padding: '1.5rem', flex: 1, overflowY: 'auto' }}>
          {loading ? (
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', height: '100%', color: 'var(--text-muted)' }}>
              Loading file content...
            </div>
          ) : error ? (
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', height: '100%', color: '#ef4444' }}>
              {error}
            </div>
          ) : isMarkdown ? (
            <div className="markdown-body" style={{ background: 'transparent' }}>
              <ReactMarkdown>{content}</ReactMarkdown>
            </div>
          ) : (
            <pre style={{ 
              margin: 0, 
              padding: '1rem', 
              background: 'rgba(0,0,0,0.3)', 
              borderRadius: '8px',
              color: 'var(--text-main)',
              fontFamily: 'monospace',
              fontSize: '0.9rem',
              overflowX: 'auto',
              whiteSpace: 'pre-wrap',
              wordBreak: 'break-word'
            }}>
              <code>{content}</code>
            </pre>
          )}
        </div>
      </div>
    </div>
  );
}
