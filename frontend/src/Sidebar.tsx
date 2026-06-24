import type { Chat } from './App';
import { MessageSquare, Trash2, Plus, Settings } from 'lucide-react';

interface SidebarProps {
  chats: Chat[];
  activeChatId: string | null;
  onSelect: (id: string) => void;
  onDelete: (id: string) => void;
  onCreate: () => void;
  onOpenSettings: () => void;
}

export default function Sidebar({ chats, activeChatId, onSelect, onDelete, onCreate, onOpenSettings }: SidebarProps) {
  return (
    <div className="glass-panel" style={{
      width: '280px',
      height: '100%',
      display: 'flex',
      flexDirection: 'column',
      padding: '1rem'
    }}>
      <div style={{ marginBottom: '2rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
        <div style={{ 
          width: '32px', 
          height: '32px', 
          background: 'var(--primary-color)',
          borderRadius: '8px',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          fontWeight: 'bold'
        }}>
          AI
        </div>
        <h1 style={{ fontSize: '1.2rem', fontWeight: 600 }}>Project Builder</h1>
      </div>

      <button 
        onClick={onCreate}
        style={{
          display: 'flex',
          alignItems: 'center',
          gap: '0.5rem',
          padding: '0.75rem',
          background: 'var(--glass-highlight)',
          border: '1px solid var(--glass-border)',
          borderRadius: '8px',
          marginBottom: '1rem',
          color: 'var(--text-main)',
          fontSize: '0.9rem'
        }}
      >
        <Plus size={18} />
        New Project
      </button>

      <div style={{ flex: 1, overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
        {chats.map(chat => (
          <div 
            key={chat.id}
            onClick={() => onSelect(chat.id)}
            style={{
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              padding: '0.75rem',
              borderRadius: '8px',
              cursor: 'pointer',
              background: activeChatId === chat.id ? 'var(--primary-color)' : 'transparent',
              color: activeChatId === chat.id ? '#fff' : 'var(--text-muted)',
              transition: 'background 0.2s',
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', overflow: 'hidden' }}>
              <MessageSquare size={16} />
              <span style={{ whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis', fontSize: '0.9rem' }}>
                {chat.title}
              </span>
            </div>
            <button 
              onClick={(e) => {
                e.stopPropagation();
                onDelete(chat.id);
              }}
              style={{
                color: activeChatId === chat.id ? 'rgba(255,255,255,0.7)' : 'var(--text-muted)',
                opacity: 0.7
              }}
            >
              <Trash2 size={16} />
            </button>
          </div>
        ))}
      </div>
      
      <button 
        onClick={onOpenSettings}
        style={{
          display: 'flex',
          alignItems: 'center',
          gap: '0.5rem',
          padding: '0.75rem',
          marginTop: '1rem',
          color: 'var(--text-muted)',
          fontSize: '0.9rem',
          transition: 'color 0.2s',
          borderTop: '1px solid var(--glass-border)',
        }}
        onMouseEnter={(e) => e.currentTarget.style.color = 'var(--text-main)'}
        onMouseLeave={(e) => e.currentTarget.style.color = 'var(--text-muted)'}
      >
        <Settings size={18} />
        Settings
      </button>
    </div>
  );
}
