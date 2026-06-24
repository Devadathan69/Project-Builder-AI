import { useState, useEffect, useRef } from 'react';
import ReactMarkdown from 'react-markdown';
import { Send, FileText, Download } from 'lucide-react';

interface Message {
  role: 'user' | 'agent';
  content: string;
}

export default function ChatWindow({ chatId, chatTitle }: { chatId: string, chatTitle: string }) {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const [toolStatus, setToolStatus] = useState<string | null>(null);
  
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    fetchHistory();
  }, [chatId]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isTyping]);

  const fetchHistory = async () => {
    try {
      const res = await fetch(`http://localhost:8000/api/chats/${chatId}/history`);
      const data = await res.json();
      setMessages(data);
    } catch (err) {
      console.error(err);
    }
  };

  const sendMessage = async () => {
    if (!input.trim() || isTyping) return;
    
    const userMsg = input.trim();
    setInput('');
    setMessages(prev => [...prev, { role: 'user', content: userMsg }]);
    setIsTyping(true);
    setToolStatus(null);
    
    // Setup SSE or fetch streaming
    try {
      const response = await fetch(`http://localhost:8000/api/chats/${chatId}/message`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: userMsg }),
      });
      
      const reader = response.body?.getReader();
      const decoder = new TextDecoder();
      
      let agentMessage = '';
      setMessages(prev => [...prev, { role: 'agent', content: '' }]);
      
      if (reader) {
        while (true) {
          const { done, value } = await reader.read();
          if (done) break;
          
          const chunk = decoder.decode(value);
          const lines = chunk.split('\n\n');
          
          for (const line of lines) {
            if (line.startsWith('data: ')) {
              const dataStr = line.substring(6);
              if (dataStr === '[DONE]') {
                setIsTyping(false);
                setToolStatus(null);
                break;
              }
              try {
                const data = JSON.parse(dataStr);
                if (data.type === 'token') {
                  agentMessage += data.content;
                  setMessages(prev => {
                    const newArr = [...prev];
                    newArr[newArr.length - 1].content = agentMessage;
                    return newArr;
                  });
                } else if (data.type === 'tool') {
                  setToolStatus(data.content);
                }
              } catch(e) {
                // Ignore parse errors from chunking
              }
            }
          }
        }
      }
    } catch (err) {
      console.error(err);
    } finally {
      setIsTyping(false);
      setToolStatus(null);
    }
  };

  return (
    <div style={{ flex: 1, display: 'flex', flexDirection: 'column', padding: '2rem', maxWidth: '1000px', margin: '0 auto', width: '100%', minHeight: 0, overflow: 'hidden' }}>
      <div style={{ paddingBottom: '1rem', borderBottom: '1px solid var(--glass-border)', marginBottom: '1rem', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <h2 style={{ fontSize: '1.2rem', fontWeight: 600 }}>{chatTitle}</h2>
      </div>
      
      <div style={{ flex: 1, overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: '1.5rem', paddingRight: '1rem' }}>
        {messages.map((msg, idx) => (
          <div key={idx} className={`animate-fade-in ${msg.role === 'user' ? 'msg-user' : 'msg-agent'}`} style={{
            display: 'flex',
            justifyContent: msg.role === 'user' ? 'flex-end' : 'flex-start'
          }}>
            <div style={{
              background: msg.role === 'user' ? 'var(--primary-color)' : 'var(--chat-bg)',
              color: msg.role === 'user' ? '#fff' : 'var(--text-main)',
              padding: '1rem 1.5rem',
              borderRadius: msg.role === 'user' ? '16px 16px 0 16px' : '16px 16px 16px 0',
              maxWidth: '80%',
              border: msg.role === 'agent' ? '1px solid var(--glass-border)' : 'none',
              backdropFilter: msg.role === 'agent' ? 'blur(12px)' : 'none',
              lineHeight: '1.5'
            }}>
              {msg.role === 'user' ? (
                msg.content
              ) : (
                <div className="markdown-body">
                  <ReactMarkdown>{msg.content}</ReactMarkdown>
                </div>
              )}
            </div>
          </div>
        ))}
        {toolStatus && (
          <div style={{ color: 'var(--text-muted)', fontStyle: 'italic', fontSize: '0.9rem', alignSelf: 'flex-start' }}>
            {toolStatus}...
          </div>
        )}
        <div ref={bottomRef} />
      </div>

      <div style={{ marginTop: '1rem', position: 'relative' }}>
        <textarea 
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
              e.preventDefault();
              sendMessage();
            }
          }}
          placeholder="Ask about your project idea..."
          style={{
            width: '100%',
            background: 'var(--chat-bg)',
            border: '1px solid var(--glass-border)',
            borderRadius: '12px',
            padding: '1rem 3rem 1rem 1rem',
            color: 'var(--text-main)',
            resize: 'none',
            outline: 'none',
            minHeight: '60px',
            maxHeight: '200px',
            backdropFilter: 'blur(12px)'
          }}
        />
        <button 
          onClick={sendMessage}
          disabled={isTyping || !input.trim()}
          style={{
            position: 'absolute',
            right: '0.75rem',
            bottom: '1rem',
            background: input.trim() ? 'var(--primary-color)' : 'rgba(255,255,255,0.1)',
            color: '#fff',
            borderRadius: '8px',
            padding: '0.5rem',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            transition: 'background 0.2s'
          }}
        >
          <Send size={18} />
        </button>
      </div>
    </div>
  );
}
