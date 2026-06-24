import { useState, useEffect } from 'react';
import Sidebar from './Sidebar.tsx';
import ChatWindow from './ChatWindow.tsx';
import SettingsModal from './SettingsModal.tsx';
import ArtifactsPanel from './ArtifactsPanel.tsx';
import FilePreviewModal from './FilePreviewModal.tsx';
import { PlusCircle } from 'lucide-react';
import './index.css';

export interface Chat {
  id: string;
  title: string;
}

const API_URL = 'http://localhost:8000/api';

function App() {
  const [chats, setChats] = useState<Chat[]>([]);
  const [activeChatId, setActiveChatId] = useState<string | null>(null);
  const [isSettingsOpen, setIsSettingsOpen] = useState(false);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [previewName, setPreviewName] = useState<string>('');

  useEffect(() => {
    fetchChats();
  }, []);

  const fetchChats = async () => {
    try {
      const res = await fetch(`${API_URL}/chats`);
      const data = await res.json();
      setChats(data);
      if (data.length > 0 && !activeChatId) {
        setActiveChatId(data[0].id);
      }
    } catch (err) {
      console.error('Failed to fetch chats', err);
    }
  };

  const createChat = async () => {
    const title = prompt('Enter project or chat name:');
    if (!title) return;

    try {
      const res = await fetch(`${API_URL}/chats`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ title }),
      });
      const newChat = await res.json();
      setChats([...chats, newChat]);
      setActiveChatId(newChat.id);
    } catch (err) {
      console.error('Failed to create chat', err);
    }
  };

  const deleteChat = async (id: string) => {
    if (!confirm('Are you sure you want to delete this chat and its memory?')) return;
    try {
      await fetch(`${API_URL}/chats/${id}`, { method: 'DELETE' });
      setChats(chats.filter((c) => c.id !== id));
      if (activeChatId === id) {
        setActiveChatId(null);
      }
    } catch (err) {
      console.error('Failed to delete chat', err);
    }
  };

  return (
    <div className="app-container" style={{ display: 'flex', width: '100%', height: '100%' }}>
      <Sidebar 
        chats={chats} 
        activeChatId={activeChatId} 
        onSelect={setActiveChatId} 
        onDelete={deleteChat}
        onCreate={createChat}
        onOpenSettings={() => setIsSettingsOpen(true)}
      />
      <div className="main-content" style={{ flex: 1, display: 'flex', flexDirection: 'column', minHeight: 0, overflow: 'hidden' }}>
        {activeChatId ? (
          <ChatWindow chatId={activeChatId} chatTitle={chats.find(c => c.id === activeChatId)?.title || ''} />
        ) : (
          <div className="empty-state" style={{ flex: 1, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', color: 'var(--text-muted)' }}>
            <h2>Welcome to Project Builder AI</h2>
            <p style={{ marginTop: '1rem', marginBottom: '2rem' }}>Create a new chat to start brainstorming or building a project spec.</p>
            <button 
              onClick={createChat}
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: '0.5rem',
                background: 'var(--primary-color)',
                color: 'white',
                padding: '0.75rem 1.5rem',
                borderRadius: '8px',
                fontSize: '1rem',
                fontWeight: 500,
                boxShadow: '0 4px 14px 0 rgba(225,29,72,0.4)',
              }}
            >
              <PlusCircle size={20} />
              New Project Chat
            </button>
          </div>
        )}
      </div>
      <ArtifactsPanel 
        onOpenFile={(url, name) => {
          setPreviewUrl(url);
          setPreviewName(name);
        }} 
      />
      {isSettingsOpen && <SettingsModal onClose={() => setIsSettingsOpen(false)} />}
      {previewUrl && (
        <FilePreviewModal 
          fileUrl={previewUrl} 
          filename={previewName} 
          onClose={() => setPreviewUrl(null)} 
        />
      )}
    </div>
  );
}

export default App;
