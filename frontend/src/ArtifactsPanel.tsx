import { useState, useEffect } from 'react';
import { FileText, Download, Folder, FileJson, FileCode, Box } from 'lucide-react';

interface Project {
  slug: string;
  files: string[];
}

interface ArtifactsPanelProps {
  onOpenFile: (url: string, filename: string) => void;
}

export default function ArtifactsPanel({ onOpenFile }: ArtifactsPanelProps) {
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

  if (projects.length === 0) {
    return (
      <div className="glass-panel" style={{ width: '300px', height: '100%', display: 'flex', flexDirection: 'column', padding: '1.5rem', borderLeft: '1px solid var(--glass-border)' }}>
        <h2 style={{ fontSize: '1.1rem', fontWeight: 600, marginBottom: '1.5rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          <Box size={18} color="var(--primary-color)" />
          Artifacts
        </h2>
        <div style={{ flex: 1, display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'var(--text-muted)', textAlign: 'center', fontSize: '0.9rem' }}>
          No artifacts generated yet. Ask the AI to build a project spec!
        </div>
      </div>
    );
  }

  const getFileIcon = (filename: string) => {
    if (filename.endsWith('.json')) return <FileJson size={14} color="var(--secondary-color)" />;
    if (filename.endsWith('.md')) return <FileText size={14} color="var(--primary-color)" />;
    if (filename.includes('code/')) return <FileCode size={14} color="#a855f7" />;
    return <FileText size={14} color="var(--text-muted)" />;
  };

  return (
    <div className="glass-panel" style={{ width: '300px', height: '100%', display: 'flex', flexDirection: 'column', padding: '1.5rem', borderLeft: '1px solid var(--glass-border)' }}>
      <h2 style={{ fontSize: '1.1rem', fontWeight: 600, marginBottom: '1.5rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
        <Box size={18} color="var(--primary-color)" />
        Artifacts
      </h2>
      <div style={{ flex: 1, overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: '1.5rem', paddingRight: '0.5rem' }}>
        {projects.map((p) => (
          <div key={p.slug} style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', fontWeight: 600, color: 'var(--text-main)', fontSize: '0.95rem' }}>
              <Folder size={16} color="var(--primary-hover)" />
              {p.slug}
            </div>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.4rem', paddingLeft: '1.5rem' }}>
              {p.files.map(f => {
                const fileUrl = `http://localhost:8000/output/${p.slug}/${f}`;
                return (
                  <div key={f} style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', fontSize: '0.85rem' }}>
                    <div 
                      style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', cursor: 'pointer', flex: 1, overflow: 'hidden' }}
                      onClick={() => onOpenFile(fileUrl, f)}
                      title="Click to view file"
                    >
                      {getFileIcon(f)}
                      <span style={{ 
                        color: 'var(--text-muted)', 
                        textDecoration: 'none',
                        whiteSpace: 'nowrap',
                        overflow: 'hidden',
                        textOverflow: 'ellipsis',
                        transition: 'color 0.2s'
                      }}
                      onMouseEnter={(e) => e.currentTarget.style.color = 'var(--text-main)'}
                      onMouseLeave={(e) => e.currentTarget.style.color = 'var(--text-muted)'}
                      >
                        {f.replace('code/', '')}
                      </span>
                    </div>
                    <a 
                      href={fileUrl} 
                      download
                      title="Download file"
                      style={{ color: 'var(--text-muted)', marginLeft: '0.5rem', transition: 'color 0.2s' }}
                      onMouseEnter={(e) => e.currentTarget.style.color = 'var(--primary-color)'}
                      onMouseLeave={(e) => e.currentTarget.style.color = 'var(--text-muted)'}
                    >
                      <Download size={14} />
                    </a>
                  </div>
                );
              })}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
