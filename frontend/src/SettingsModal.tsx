import { useState, useEffect } from 'react';
import { X, Trash2, Brain } from 'lucide-react';

interface Memory {
  id: string;
  content: string;
}

interface SettingsModalProps {
  onClose: () => void;
}

export default function SettingsModal({ onClose }: SettingsModalProps) {
  const [memories, setMemories] = useState<Memory[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchMemories();
  }, []);

  const fetchMemories = async () => {
    try {
      const res = await fetch('http://localhost:8000/api/memories');
      const data = await res.json();
      setMemories(data);
    } catch (err) {
      console.error('Failed to fetch memories', err);
    } finally {
      setLoading(false);
    }
  };

  const deleteMemory = async (id: string) => {
    try {
      await fetch(`http://localhost:8000/api/memories/${id}`, { method: 'DELETE' });
      setMemories(memories.filter((m) => m.id !== id));
    } catch (err) {
      console.error('Failed to delete memory', err);
    }
  };

  return (
    <div style={{
      position: 'fixed',
      inset: 0,
      backgroundColor: 'rgba(0, 0, 0, 0.6)',
      backdropFilter: 'blur(4px)',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      zIndex: 50
    }}>
      <div style={{
        background: 'var(--bg-gradient)',
        border: '1px solid var(--glass-border)',
        borderRadius: '16px',
        width: '90%',
        maxWidth: '500px',
        maxHeight: '80vh',
        display: 'flex',
        flexDirection: 'column',
        boxShadow: '0 10px 25px rgba(0, 0, 0, 0.5)'
      }}>
        <div style={{
          padding: '1.5rem',
          borderBottom: '1px solid var(--glass-border)',
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center'
        }}>
          <h2 style={{ fontSize: '1.25rem', fontWeight: 600, display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <Brain size={20} color="var(--primary-color)" />
            AI Memories
          </h2>
          <button 
            onClick={onClose}
            style={{ color: 'var(--text-muted)', cursor: 'pointer' }}
          >
            <X size={20} />
          </button>
        </div>
        
        <div style={{ padding: '1.5rem', flex: 1, overflowY: 'auto' }}>
          <p style={{ color: 'var(--text-muted)', marginBottom: '1.5rem', fontSize: '0.9rem', lineHeight: 1.5 }}>
            The AI learns and remembers details about you and your projects to provide better assistance. You can manage these memories below.
          </p>
          
          {loading ? (
            <div style={{ textAlign: 'center', color: 'var(--text-muted)' }}>Loading memories...</div>
          ) : memories.length === 0 ? (
            <div style={{ 
              textAlign: 'center', 
              padding: '2rem', 
              color: 'var(--text-muted)',
              background: 'var(--chat-bg)',
              borderRadius: '8px'
            }}>
              No memories stored yet.
            </div>
          ) : (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
              {memories.map((memory) => (
                <div key={memory.id} style={{
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center',
                  background: 'var(--chat-bg)',
                  padding: '1rem',
                  borderRadius: '8px',
                  border: '1px solid var(--glass-highlight)',
                  gap: '1rem'
                }}>
                  <span style={{ fontSize: '0.95rem', lineHeight: 1.4, color: 'var(--text-main)', flex: 1 }}>
                    {memory.content}
                  </span>
                  <button
                    onClick={() => deleteMemory(memory.id)}
                    style={{
                      color: 'var(--text-muted)',
                      padding: '0.5rem',
                      borderRadius: '4px',
                      cursor: 'pointer',
                      transition: 'color 0.2s',
                    }}
                    onMouseEnter={(e) => e.currentTarget.style.color = '#ef4444'}
                    onMouseLeave={(e) => e.currentTarget.style.color = 'var(--text-muted)'}
                    title="Delete memory"
                  >
                    <Trash2 size={18} />
                  </button>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
