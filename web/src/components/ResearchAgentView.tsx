import React, { useState } from 'react';
import {
  Sparkles,
  ArrowRight,
  ShieldCheck,
  FileText,
  Table,
  CheckCircle2,
  AlertTriangle,
  ExternalLink,
  Copy,
  Download,
  BookmarkPlus,
  RefreshCw,
  Clock,
  Layers,
  ChevronRight,
  Info,
} from 'lucide-react';
import { ResearchSession, submitResearch, saveCitation } from '../api';

interface ResearchAgentViewProps {
  mockMode: boolean;
  initialQuery?: string;
  onSaveCitationSuccess?: () => void;
}

export const ResearchAgentView: React.FC<ResearchAgentViewProps> = ({
  mockMode,
  initialQuery = '',
  onSaveCitationSuccess,
}) => {
  const [query, setQuery] = useState(initialQuery);
  const [loading, setLoading] = useState(false);
  const [activeTab, setActiveTab] = useState<'report' | 'evidence' | 'gaps' | 'sources'>('report');
  const [session, setSession] = useState<ResearchSession | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [savedCount, setSavedCount] = useState<number>(0);
  const [copied, setCopied] = useState(false);

  const stages = [
    { name: 'Planner', desc: 'Query decomposition into subtasks' },
    { name: 'Searcher', desc: 'Parallel multi-source scholarly retrieval' },
    { name: 'Extractor', desc: 'Verbatim fact & claim extraction' },
    { name: 'Verifier', desc: 'NLI sentence-level support & contradiction' },
    { name: 'Gap Detector', desc: 'Completeness check & unanswered subtasks' },
    { name: 'Reporter', desc: 'Cited academic report synthesis' },
  ];

  const handleStartResearch = async (e?: React.FormEvent) => {
    if (e) e.preventDefault();
    if (!query.trim()) return;

    setLoading(true);
    setError(null);
    try {
      const res = await submitResearch(query.trim(), mockMode);
      setSession(res);
      setActiveTab('report');
    } catch (err: any) {
      setError(err.message || 'Failed to execute research workflow');
    } finally {
      setLoading(false);
    }
  };

  const handleCopyReport = () => {
    if (!session?.report_md) return;
    navigator.clipboard.writeText(session.report_md);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const handleDownloadMarkdown = () => {
    if (!session?.report_md) return;
    const blob = new Blob([session.report_md], { type: 'text/markdown' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `research_report_${session.session_id.slice(0, 8)}.md`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const handleSaveAllEvidenceToCitations = async () => {
    if (!session?.evidence) return;
    let count = 0;
    for (const item of session.evidence) {
      try {
        await saveCitation({
          title: item.source_title || 'Research Evidence Source',
          abstract: item.snippet,
          url: item.source_url,
          notes: `Extracted claim: ${item.claim}`,
          source: 'research_agent',
        });
        count++;
      } catch (e) {
        // continue
      }
    }
    setSavedCount(count);
    if (onSaveCitationSuccess) onSaveCitationSuccess();
  };

  return (
    <div className="max-w-6xl mx-auto space-y-8">
      
      {/* ── HEADER ────────────────────────────────────────────────────────── */}
      <div>
        <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-[#FD7C47] mb-1">
          <Sparkles className="w-3.5 h-3.5" />
          <span>Autonomous Research Agent • LangGraph Pipeline</span>
        </div>
        <h1 className="text-2xl sm:text-3xl font-bold text-[#1C1917] dark:text-[#FAF9F8] font-serif-academic">
          Autonomous Research Studio
        </h1>
        <p className="text-sm text-[#78716C] dark:text-[#A8A29E] mt-1">
          Decompose research inquiries into multi-query planning, factual claim extraction, NLI contradiction verification, and cited academic synthesis.
        </p>
      </div>

      {/* ── COMPOSER FORM ─────────────────────────────────────────────────── */}
      <div className="bg-white dark:bg-[#1A1715] rounded-2xl p-5 border border-[#E8E5E1] dark:border-[#38322D] shadow-sm">
        <form onSubmit={handleStartResearch} className="space-y-4">
          <div>
            <label className="block text-xs font-semibold uppercase tracking-wider text-[#78716C] dark:text-[#A8A29E] mb-2">
              Formulate Research Question
            </label>
            <textarea
              rows={3}
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="e.g. What are the key architectural tradeoffs in multi-agent LLM systems, and how do they balance communication overhead against task completion rates?"
              className="w-full p-3 rounded-xl border border-[#E8E5E1] dark:border-[#38322D] bg-[#FCFCFB] dark:bg-[#12100E] text-[#1C1917] dark:text-[#FAF9F8] text-sm focus:outline-none focus:border-[#FD7C47] focus:ring-1 focus:ring-[#FD7C47]"
            />
          </div>

          <div className="flex flex-col sm:flex-row items-center justify-between gap-3 pt-1">
            <div className="flex items-center gap-2 text-xs text-[#78716C] dark:text-[#A8A29E]">
              <span className="w-2 h-2 rounded-full bg-[#FD7C47]" />
              <span>Multi-Agent LangGraph • Verified Citations Only</span>
            </div>

            <div className="flex items-center gap-3 w-full sm:w-auto">
              <button
                type="button"
                onClick={() => {
                  setQuery('');
                  setSession(null);
                }}
                className="px-4 py-2.5 rounded-xl border border-[#E8E5E1] dark:border-[#38322D] text-xs font-medium text-[#78716C] hover:text-[#1C1917] transition-colors"
              >
                Clear
              </button>

              <button
                type="submit"
                disabled={loading || !query.trim()}
                className="flex-1 sm:flex-none flex items-center justify-center gap-2 px-6 py-2.5 rounded-xl bg-[#FD7C47] hover:bg-[#E86731] disabled:opacity-50 text-white font-medium text-sm shadow-sm shadow-[#FD7C47]/20 transition-all hover:scale-[1.01]"
              >
                {loading ? (
                  <>
                    <RefreshCw className="w-4 h-4 animate-spin" />
                    <span>Investigating Literature…</span>
                  </>
                ) : (
                  <>
                    <span>Start Autonomous Research</span>
                    <ArrowRight className="w-4 h-4" />
                  </>
                )}
              </button>
            </div>
          </div>
        </form>
      </div>

      {/* ── ERROR ALERT ───────────────────────────────────────────────────── */}
      {error && (
        <div className="p-4 rounded-xl bg-rose-50 dark:bg-rose-950/20 border border-rose-200 dark:border-rose-800 text-rose-700 dark:text-rose-300 text-sm flex items-center gap-2">
          <AlertTriangle className="w-4 h-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {/* ── PIPELINE STAGES TRACKER ───────────────────────────────────────── */}
      <div className="bg-[#FAF9F8] dark:bg-[#171412] p-4 rounded-2xl border border-[#E8E5E1] dark:border-[#2C2723]">
        <div className="text-xs font-semibold text-[#78716C] dark:text-[#A8A29E] mb-3 flex items-center gap-2">
          <Layers className="w-3.5 h-3.5 text-[#FD7C47]" />
          <span>Autonomous Graph Execution Stages</span>
        </div>
        <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-2">
          {stages.map((stg, i) => (
            <div
              key={i}
              className={`p-2.5 rounded-xl border text-xs transition-colors ${
                loading
                  ? 'bg-white dark:bg-[#1A1715] border-[#FD7C47]/30 text-[#FD7C47]'
                  : session
                  ? 'bg-white dark:bg-[#1A1715] border-emerald-500/30 text-emerald-600 dark:text-emerald-400'
                  : 'bg-white dark:bg-[#1A1715] border-[#E8E5E1] dark:border-[#38322D] text-[#78716C] dark:text-[#A8A29E]'
              }`}
            >
              <div className="flex items-center gap-1 font-semibold mb-0.5">
                <span>{i + 1}. {stg.name}</span>
              </div>
              <div className="text-[10px] text-[#A8A29E] line-clamp-1">
                {stg.desc}
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* ── RESEARCH RESULTS & REPORT STUDIO ──────────────────────────────── */}
      {session && (
        <div className="space-y-6 animate-in fade-in duration-300">
          
          {/* Summary Telemetry Strip */}
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
            <div className="p-4 rounded-2xl bg-white dark:bg-[#1A1715] border border-[#E8E5E1] dark:border-[#38322D]">
              <div className="text-xs text-[#78716C] dark:text-[#A8A29E]">Evidence Chunks</div>
              <div className="text-2xl font-bold text-[#1C1917] dark:text-[#FAF9F8] mt-1">
                {session.evidence?.length || 0}
              </div>
            </div>

            <div className="p-4 rounded-2xl bg-white dark:bg-[#1A1715] border border-[#E8E5E1] dark:border-[#38322D]">
              <div className="text-xs text-[#78716C] dark:text-[#A8A29E]">Verified Claims</div>
              <div className="text-2xl font-bold text-emerald-600 dark:text-emerald-400 mt-1">
                {session.evidence?.filter(e => e.verified).length || 0}
              </div>
            </div>

            <div className="p-4 rounded-2xl bg-white dark:bg-[#1A1715] border border-[#E8E5E1] dark:border-[#38322D]">
              <div className="text-xs text-[#78716C] dark:text-[#A8A29E]">Unique Sources</div>
              <div className="text-2xl font-bold text-[#1C1917] dark:text-[#FAF9F8] mt-1">
                {session.source_urls?.length || 0}
              </div>
            </div>

            <div className="p-4 rounded-2xl bg-white dark:bg-[#1A1715] border border-[#E8E5E1] dark:border-[#38322D]">
              <div className="text-xs text-[#78716C] dark:text-[#A8A29E]">Identified Gaps</div>
              <div className="text-2xl font-bold text-amber-600 dark:text-amber-400 mt-1">
                {session.gaps?.length || 0}
              </div>
            </div>
          </div>

          {/* Tab Navigation */}
          <div className="flex items-center justify-between border-b border-[#E8E5E1] dark:border-[#2C2723] overflow-x-auto">
            <div className="flex items-center gap-1">
              <button
                onClick={() => setActiveTab('report')}
                className={`flex items-center gap-2 px-4 py-3 text-sm font-medium border-b-2 transition-colors ${
                  activeTab === 'report'
                    ? 'border-[#FD7C47] text-[#FD7C47] font-semibold'
                    : 'border-transparent text-[#78716C] hover:text-[#1C1917]'
                }`}
              >
                <FileText className="w-4 h-4" />
                <span>Academic Report</span>
              </button>

              <button
                onClick={() => setActiveTab('evidence')}
                className={`flex items-center gap-2 px-4 py-3 text-sm font-medium border-b-2 transition-colors ${
                  activeTab === 'evidence'
                    ? 'border-[#FD7C47] text-[#FD7C47] font-semibold'
                    : 'border-transparent text-[#78716C] hover:text-[#1C1917]'
                }`}
              >
                <Table className="w-4 h-4" />
                <span>Evidence Ledger ({session.evidence?.length || 0})</span>
              </button>

              <button
                onClick={() => setActiveTab('gaps')}
                className={`flex items-center gap-2 px-4 py-3 text-sm font-medium border-b-2 transition-colors ${
                  activeTab === 'gaps'
                    ? 'border-[#FD7C47] text-[#FD7C47] font-semibold'
                    : 'border-transparent text-[#78716C] hover:text-[#1C1917]'
                }`}
              >
                <AlertTriangle className="w-4 h-4" />
                <span>Gaps & Conflicts ({session.gaps?.length || 0})</span>
              </button>

              <button
                onClick={() => setActiveTab('sources')}
                className={`flex items-center gap-2 px-4 py-3 text-sm font-medium border-b-2 transition-colors ${
                  activeTab === 'sources'
                    ? 'border-[#FD7C47] text-[#FD7C47] font-semibold'
                    : 'border-transparent text-[#78716C] hover:text-[#1C1917]'
                }`}
              >
                <ExternalLink className="w-4 h-4" />
                <span>Sources & Citations ({session.source_urls?.length || 0})</span>
              </button>
            </div>

            {/* Actions for current report */}
            <div className="flex items-center gap-2 pb-2">
              <button
                onClick={handleCopyReport}
                className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-[#E8E5E1] dark:border-[#38322D] text-xs font-medium hover:border-[#FD7C47] text-[#57534E] dark:text-[#D6D3D1] transition-colors"
              >
                <Copy className="w-3.5 h-3.5" />
                <span>{copied ? 'Copied!' : 'Copy'}</span>
              </button>

              <button
                onClick={handleDownloadMarkdown}
                className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-[#E8E5E1] dark:border-[#38322D] text-xs font-medium hover:border-[#FD7C47] text-[#57534E] dark:text-[#D6D3D1] transition-colors"
              >
                <Download className="w-3.5 h-3.5" />
                <span>Markdown</span>
              </button>

              <button
                onClick={handleSaveAllEvidenceToCitations}
                className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-[#FD7C47]/10 text-[#FD7C47] border border-[#FD7C47]/25 text-xs font-medium hover:bg-[#FD7C47] hover:text-white transition-colors"
              >
                <BookmarkPlus className="w-3.5 h-3.5" />
                <span>{savedCount > 0 ? `Saved (${savedCount})` : 'Save to Library'}</span>
              </button>
            </div>
          </div>

          {/* ── TAB CONTENT: REPORT ─────────────────────────────────────────── */}
          {activeTab === 'report' && (
            <div className="bg-white dark:bg-[#1A1715] rounded-2xl p-8 border border-[#E8E5E1] dark:border-[#38322D] shadow-sm">
              <div className="prose dark:prose-invert max-w-none font-serif-academic leading-relaxed space-y-4 text-[#1C1917] dark:text-[#FAF9F8]">
                {session.report_md.split('\n\n').map((para, i) => {
                  if (para.startsWith('# ')) {
                    return <h1 key={i} className="text-2xl sm:text-3xl font-bold tracking-tight mb-4 border-b pb-2">{para.replace('# ', '')}</h1>;
                  }
                  if (para.startsWith('## ')) {
                    return <h2 key={i} className="text-xl sm:text-2xl font-bold tracking-tight mt-6 mb-3 text-[#FD7C47]">{para.replace('## ', '')}</h2>;
                  }
                  if (para.startsWith('### ')) {
                    return <h3 key={i} className="text-lg font-semibold tracking-tight mt-4 mb-2">{para.replace('### ', '')}</h3>;
                  }
                  if (para.startsWith('- ')) {
                    return (
                      <ul key={i} className="list-disc pl-5 space-y-1 text-sm">
                        {para.split('\n').map((li, j) => (
                          <li key={j}>{li.replace('- ', '')}</li>
                        ))}
                      </ul>
                    );
                  }
                  return <p key={i} className="text-base text-[#44403C] dark:text-[#D6D3D1]">{para}</p>;
                })}
              </div>
            </div>
          )}

          {/* ── TAB CONTENT: EVIDENCE LEDGER ─────────────────────────────────── */}
          {activeTab === 'evidence' && (
            <div className="bg-white dark:bg-[#1A1715] rounded-2xl border border-[#E8E5E1] dark:border-[#38322D] overflow-hidden shadow-sm">
              <div className="overflow-x-auto">
                <table className="w-full text-left text-xs">
                  <thead className="bg-[#FAF9F8] dark:bg-[#171412] border-b border-[#E8E5E1] dark:border-[#2C2723] text-[#78716C] dark:text-[#A8A29E] uppercase tracking-wider font-semibold">
                    <tr>
                      <th className="p-3 w-1/4">Claim</th>
                      <th className="p-3 w-1/3">Verbatim Text Snippet</th>
                      <th className="p-3">Source & Verification</th>
                      <th className="p-3 text-right">Action</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-[#E8E5E1] dark:divide-[#2C2723]">
                    {session.evidence?.map((item, idx) => (
                      <tr key={idx} className="hover:bg-[#FCFCFB] dark:hover:bg-[#1F1B18] transition-colors">
                        <td className="p-3 align-top font-medium text-[#1C1917] dark:text-[#FAF9F8]">
                          {item.claim}
                        </td>
                        <td className="p-3 align-top text-[#57534E] dark:text-[#D6D3D1] font-mono text-[11px] bg-[#FAF9F8] dark:bg-[#12100E] p-2 rounded m-1">
                          "{item.snippet}"
                        </td>
                        <td className="p-3 align-top space-y-1">
                          <div className="font-semibold text-[#1C1917] dark:text-[#FAF9F8] truncate max-w-xs">
                            {item.source_title || 'Peer-Reviewed Source'}
                          </div>
                          <div>
                            <span className={`inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-semibold ${
                              item.verified
                                ? 'bg-emerald-100 dark:bg-emerald-950/40 text-emerald-700 dark:text-emerald-400'
                                : 'bg-amber-100 dark:bg-amber-950/40 text-amber-700 dark:text-amber-400'
                            }`}>
                              <CheckCircle2 className="w-3 h-3" />
                              <span>{item.verification_label || (item.verified ? 'VERIFIED' : 'UNVERIFIED')}</span>
                            </span>
                          </div>
                        </td>
                        <td className="p-3 align-top text-right">
                          <a
                            href={item.source_url}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="inline-flex items-center gap-1 text-[#FD7C47] hover:underline"
                          >
                            <span>Inspect</span>
                            <ExternalLink className="w-3 h-3" />
                          </a>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}

          {/* ── TAB CONTENT: GAPS & CONTRADICTIONS ───────────────────────────── */}
          {activeTab === 'gaps' && (
            <div className="space-y-4">
              <div className="bg-white dark:bg-[#1A1715] rounded-2xl p-6 border border-[#E8E5E1] dark:border-[#38322D] shadow-sm">
                <h3 className="text-base font-semibold text-[#1C1917] dark:text-[#FAF9F8] mb-3 flex items-center gap-2">
                  <AlertTriangle className="w-4 h-4 text-amber-500" />
                  <span>Unanswered Research Subtasks & Literature Gaps</span>
                </h3>
                {session.gaps && session.gaps.length > 0 ? (
                  <ul className="space-y-2">
                    {session.gaps.map((gap, i) => (
                      <li key={i} className="p-3 rounded-xl bg-amber-50/50 dark:bg-amber-950/10 border border-amber-200/60 dark:border-amber-800/40 text-xs text-amber-800 dark:text-amber-300 flex items-start gap-2">
                        <span className="font-bold shrink-0">{i + 1}.</span>
                        <span>{gap}</span>
                      </li>
                    ))}
                  </ul>
                ) : (
                  <p className="text-sm text-[#78716C]">No evidence gaps identified for this research query.</p>
                )}
              </div>
            </div>
          )}

          {/* ── TAB CONTENT: SOURCES ────────────────────────────────────────── */}
          {activeTab === 'sources' && (
            <div className="bg-white dark:bg-[#1A1715] rounded-2xl p-6 border border-[#E8E5E1] dark:border-[#38322D] shadow-sm space-y-3">
              <h3 className="text-base font-semibold text-[#1C1917] dark:text-[#FAF9F8] mb-2">
                Referenced Academic Sources
              </h3>
              {session.source_urls?.map((url, i) => (
                <div key={i} className="flex items-center justify-between p-3 rounded-xl border border-[#E8E5E1] dark:border-[#38322D] hover:border-[#FD7C47] transition-colors">
                  <div className="flex items-center gap-3 overflow-hidden">
                    <span className="text-xs font-mono text-[#A8A29E] w-6 shrink-0">[{i + 1}]</span>
                    <span className="text-xs text-[#1C1917] dark:text-[#FAF9F8] truncate">{url}</span>
                  </div>
                  <a
                    href={url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="flex items-center gap-1 text-xs text-[#FD7C47] hover:underline shrink-0 ml-4"
                  >
                    <span>Open DOI/Link</span>
                    <ExternalLink className="w-3.5 h-3.5" />
                  </a>
                </div>
              ))}
            </div>
          )}

        </div>
      )}

    </div>
  );
};
