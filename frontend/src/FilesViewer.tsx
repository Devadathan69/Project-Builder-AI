import { useState, useEffect } from 'react';
import { FileText, Download, Folder } from 'lucide-react';

interface Project {
  slug: string;
  files: string[];
}

export default function FilesViewer() {
  const [projects, setProjects] = useState<Project[]>([]);

  const fetchProjects = async () => {
    try {
      const res = await fetch('http://localhost:8000/api/projects');
      const data = await res.json();
      setProjects(data);
    } catch (err) {
      console.error(err);
    }
  };

  useEffect(() => {
    fetchProjects();
    const interval = setInterval(fetchProjects, 5000);
    return () => clearInterval(interval);
  }, []);

  if (projects.length === 0) return null;

  return (
    <div style={{ padding: '1rem', borderTop: '1px solid var(--glass-border)', marginTop: 'auto' }}>
      <h3 style={{ fontSize: '0.9rem', color: 'var(--text-muted)', marginBottom: '0.5rem', textTransform: 'uppercase', letterSpacing: '1px' }}>
        Generated Files
      </h3>
      <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem', maxHeight: '30vh', overflowY: 'auto' }}>
        {projects.map((p) => (
          <div key={p.slug} style={{ background: 'var(--chat-bg)', borderRadius: '8px', padding: '0.75rem' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.5rem', fontWeight: 600 }}>
              <Folder size={16} color="var(--primary-color)" />
              {p.slug}
            </div>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.25rem', paddingLeft: '1.5rem' }}>
              {p.files.map(f => (
                <div key={f} style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', fontSize: '0.85rem' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                    <FileText size={14} color="var(--text-muted)" />
                    <a 
                      href={`http://localhost:8000/output/${p.slug}/${f}`} 
                      target="_blank" 
                      rel="noopener noreferrer"
                      style={{ color: 'var(--text-main)', textDecoration: 'none' }}
                    >
                      {f}
                    </a>
                  </div>
                  <a 
                    href={`http://localhost:8000/output/${p.slug}/${f}`} 
                    download
                    style={{ color: 'var(--primary-color)' }}
                  >
                    <Download size={14} />
                  </a>
                </div>
              ))}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
