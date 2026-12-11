import React, { useEffect, useState } from 'react';
import { ArrowRight, FolderOpen } from 'lucide-react';
import { listSessions } from '../api';

interface ResearchLibraryViewProps {
  onSelectSession: (query: string) => void;
}

interface SessionSummary {
  session_id: string;
  query: string;
  status: string;
}

export const ResearchLibraryView: React.FC<ResearchLibraryViewProps> = ({ onSelectSession }) => {
  const [sessions, setSessions] = useState<SessionSummary[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;
    listSessions()
      .then((items) => {
        if (active) setSessions(items);
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => { active = false; };
  }, []);

  return (
    <div className="max-w-6xl mx-auto space-y-6">
      <header>
        <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-[#2563EB] mb-1">
          <FolderOpen className="w-3.5 h-3.5" />
          <span>Saved investigations</span>
        </div>
        <h1 className="text-2xl sm:text-3xl font-bold text-[#0F172A]">Research Library</h1>
        <p className="text-sm text-[#64748B] mt-1">
          Previous research questions returned by your backend. Select one to reuse its question in a new investigation.
        </p>
      </header>

      <section className="bg-white rounded-2xl border border-[#E2E8F0] overflow-hidden">
        {loading ? (
          <p className="p-6 text-sm text-[#64748B]">Loading research history…</p>
        ) : sessions.length === 0 ? (
          <div className="p-8 text-center">
            <FolderOpen className="w-8 h-8 text-[#94A3B8] mx-auto mb-3" />
            <h2 className="text-sm font-semibold text-[#0F172A]">No saved investigations yet</h2>
            <p className="text-xs text-[#64748B] mt-1">Completed research sessions will appear here.</p>
          </div>
        ) : (
          <div className="divide-y divide-[#E2E8F0]">
            {sessions.map((session) => (
              <div key={session.session_id} className="p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                <div className="space-y-1 min-w-0">
                  <p className="text-sm font-semibold text-[#0F172A]">{session.query}</p>
                  <div className="flex flex-wrap items-center gap-2 text-xs text-[#64748B]">
                    <span className="font-mono">{session.session_id.slice(0, 16)}</span>
                    <span>•</span>
                    <span>{session.status}</span>
                  </div>
                </div>
                <button
                  onClick={() => onSelectSession(session.query)}
                  className="inline-flex items-center gap-1 px-3.5 py-2 rounded-lg border border-[#E2E8F0] hover:border-[#93C5FD] hover:text-[#1D4ED8] text-xs font-medium shrink-0"
                >
                  <span>Reuse question</span>
                  <ArrowRight className="w-3.5 h-3.5" />
                </button>
              </div>
            ))}
          </div>
        )}
      </section>
    </div>
  );
};

export default ResearchLibraryView;
