import React, { useState, useEffect } from 'react';
import {
  BarChart3,
  Clock,
  CheckCircle2,
  AlertTriangle,
  Layers,
  ArrowRight,
  Database,
  Search,
} from 'lucide-react';
import { listSessions } from '../api';

interface AnalyticsViewProps {
  onSelectSession: (sessionId: string) => void;
}

export const AnalyticsView: React.FC<AnalyticsViewProps> = ({ onSelectSession }) => {
  const [sessions, setSessions] = useState<Array<{ session_id: string; query: string; status: string }>>([]);

  useEffect(() => {
    loadSessionsList();
  }, []);

  const loadSessionsList = async () => {
    const list = await listSessions();
    setSessions(list);
  };

  return (
    <div className="max-w-6xl mx-auto space-y-8">
      
      {/* ── HEADER ────────────────────────────────────────────────────────── */}
      <div>
        <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-[#FD7C47] mb-1">
          <BarChart3 className="w-3.5 h-3.5" />
          <span>Platform Verification Telemetry</span>
        </div>
        <h1 className="text-2xl sm:text-3xl font-bold text-[#1C1917] dark:text-[#FAF9F8] font-serif-academic">
          Research History & Analytics
        </h1>
        <p className="text-sm text-[#78716C] dark:text-[#A8A29E] mt-1">
          Live archive of research investigations returned by the backend. Verification and latency metrics will appear when the API records those measurements.
        </p>
      </div>

      {/* Only display metrics backed by the current API; avoid synthetic telemetry. */}
      {/* ── SESSION ARCHIVE TABLE ─────────────────────────────────────────── */}
      <div className="bg-white dark:bg-[#1A1715] rounded-2xl border border-[#E8E5E1] dark:border-[#38322D] overflow-hidden shadow-sm">
        <div className="p-4 border-b border-[#E8E5E1] dark:border-[#2C2723] bg-[#FAF9F8] dark:bg-[#171412] flex items-center justify-between">
          <span className="text-xs font-semibold uppercase tracking-wider text-[#78716C]">
            Archived Research Investigations
          </span>
          <span className="text-xs text-[#A8A29E]">Stored in local SQLite database</span>
        </div>

        <div className="divide-y divide-[#E8E5E1] dark:divide-[#2C2723]">
          {sessions.map((sess, idx) => (
            <div
              key={idx}
              className="p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-3 hover:bg-[#FCFCFB] dark:hover:bg-[#1F1B18] transition-colors"
            >
              <div className="space-y-1">
                <div className="text-sm font-semibold text-[#1C1917] dark:text-[#FAF9F8]">
                  {sess.query}
                </div>
                <div className="flex items-center gap-3 text-xs text-[#78716C]">
                  <span className="font-mono text-[11px] text-[#A8A29E]">ID: {sess.session_id.slice(0, 16)}</span>
                  <span>•</span>
                  <span className="inline-flex items-center gap-1 text-emerald-600 font-medium">
                    <CheckCircle2 className="w-3 h-3" />
                    <span>{sess.status.toUpperCase()}</span>
                  </span>
                </div>
              </div>

              <button
                onClick={() => onSelectSession(sess.session_id)}
                className="flex items-center gap-1 px-3.5 py-1.5 rounded-lg border border-[#E8E5E1] dark:border-[#38322D] hover:border-[#FD7C47] hover:text-[#FD7C47] text-xs font-medium transition-colors shrink-0"
              >
                <span>Load Report Studio</span>
                <ArrowRight className="w-3.5 h-3.5" />
              </button>
            </div>
          ))}
        </div>
      </div>

    </div>
  );
};
