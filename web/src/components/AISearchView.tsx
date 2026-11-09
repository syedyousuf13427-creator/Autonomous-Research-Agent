import React, { useState, useEffect } from 'react';
import {
  Search,
  BookOpen,
  BookmarkPlus,
  Sparkles,
  ExternalLink,
  Quote,
  Filter,
  Check,
  RefreshCw,
  SlidersHorizontal,
} from 'lucide-react';
import { Paper, searchLiterature, saveCitation } from '../api';

interface AISearchViewProps {
  mockMode: boolean;
  onLaunchDeepResearch: (topic: string) => void;
  onOpenPDFChat: (paperTitle: string) => void;
  onSaveCitationSuccess?: () => void;
}

export const AISearchView: React.FC<AISearchViewProps> = ({
  mockMode,
  onLaunchDeepResearch,
  onOpenPDFChat,
  onSaveCitationSuccess,
}) => {
  const [query, setQuery] = useState('transformer neural networks attention mechanism');
  const [papers, setPapers] = useState<Paper[]>([]);
  const [loading, setLoading] = useState(false);
  const [selectedSource, setSelectedSource] = useState<string>('all');
  const [savedIds, setSavedIds] = useState<Record<string, boolean>>({});
  const [copiedId, setCopiedId] = useState<string | null>(null);

  const sources = [
    { id: 'all', label: 'All Databases (200M+)' },
    { id: 'semantic_scholar', label: 'Semantic Scholar' },
    { id: 'arxiv', label: 'arXiv' },
    { id: 'crossref', label: 'CrossRef' },
    { id: 'openalex', label: 'OpenAlex' },
  ];

  const handleSearch = async (e?: React.FormEvent) => {
    if (e) e.preventDefault();
    if (!query.trim()) return;

    setLoading(true);
    try {
      const activeSources = selectedSource === 'all' ? undefined : [selectedSource];
      const results = await searchLiterature(query.trim(), activeSources, 15, mockMode);
      setPapers(results);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    handleSearch();
  }, [selectedSource]);

  const handleSave = async (paper: Paper) => {
    try {
      await saveCitation({
        title: paper.title,
        authors: paper.authors,
        abstract: paper.abstract,
        venue: paper.venue,
        year: paper.year,
        doi: paper.doi,
        arxiv_id: paper.arxiv_id,
        url: paper.url,
        source: 'ai_search',
      });
      setSavedIds(prev => ({ ...prev, [paper.title]: true }));
      if (onSaveCitationSuccess) onSaveCitationSuccess();
    } catch (err) {
      console.error(err);
    }
  };

  const handleCiteCopy = (paper: Paper) => {
    const authorsStr = paper.authors?.length ? paper.authors.join(', ') : 'Unknown Author';
    const citationStr = `${authorsStr} (${paper.year || 'n.d.'}). ${paper.title}. ${paper.venue || ''}. ${paper.url}`;
    navigator.clipboard.writeText(citationStr);
    setCopiedId(paper.title);
    setTimeout(() => setCopiedId(null), 2000);
  };

  return (
    <div className="max-w-6xl mx-auto space-y-6">
      
      {/* ── HEADER ────────────────────────────────────────────────────────── */}
      <div>
        <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-[#FD7C47] mb-1">
          <Search className="w-3.5 h-3.5" />
          <span>Scholarly Literature Discovery</span>
        </div>
        <h1 className="text-2xl sm:text-3xl font-bold text-[#1C1917] dark:text-[#FAF9F8] font-serif-academic">
          AI Literature Search
        </h1>
        <p className="text-sm text-[#78716C] dark:text-[#A8A29E] mt-1">
          Search across 200M+ academic articles with automated citation metrics, full-text links, and one-click deep research handoff.
        </p>
      </div>

      {/* ── SEARCH BAR & FILTERS ─────────────────────────────────────────── */}
      <div className="bg-white dark:bg-[#1A1715] rounded-2xl p-4 border border-[#E8E5E1] dark:border-[#38322D] shadow-sm space-y-3">
        <form onSubmit={handleSearch} className="flex gap-2">
          <div className="relative flex-1">
            <Search className="absolute left-3.5 top-1/2 -translate-y-1/2 w-4 h-4 text-[#A8A29E]" />
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Search by keywords, title, author, or DOI…"
              className="w-full pl-10 pr-4 py-2.5 rounded-xl border border-[#E8E5E1] dark:border-[#38322D] bg-[#FCFCFB] dark:bg-[#12100E] text-sm text-[#1C1917] dark:text-[#FAF9F8] focus:outline-none focus:border-[#FD7C47]"
            />
          </div>
          <button
            type="submit"
            disabled={loading}
            className="flex items-center gap-2 px-5 py-2.5 rounded-xl bg-[#FD7C47] hover:bg-[#E86731] text-white text-sm font-medium transition-all shadow-sm shadow-[#FD7C47]/20 shrink-0"
          >
            {loading ? <RefreshCw className="w-4 h-4 animate-spin" /> : <Search className="w-4 h-4" />}
            <span>Search</span>
          </button>
        </form>

        {/* Source Pills */}
        <div className="flex items-center gap-1.5 overflow-x-auto pt-1 pb-0.5 text-xs">
          <span className="text-[11px] font-semibold text-[#A8A29E] uppercase tracking-wider mr-1 shrink-0">
            Sources:
          </span>
          {sources.map((s) => (
            <button
              key={s.id}
              onClick={() => setSelectedSource(s.id)}
              className={`px-3 py-1 rounded-lg border text-xs font-medium transition-colors shrink-0 ${
                selectedSource === s.id
                  ? 'bg-[#FD7C47] text-white border-[#FD7C47]'
                  : 'bg-[#FAF9F8] dark:bg-[#171412] border-[#E8E5E1] dark:border-[#38322D] text-[#57534E] dark:text-[#D6D3D1] hover:border-[#FD7C47]'
              }`}
            >
              {s.label}
            </button>
          ))}
        </div>
      </div>

      {/* ── RESULTS LIST ─────────────────────────────────────────────────── */}
      <div className="space-y-4">
        <div className="flex items-center justify-between text-xs text-[#78716C] dark:text-[#A8A29E] px-1">
          <span>Found {papers.length} scholarly papers</span>
          <span>Aggregated from Semantic Scholar, arXiv, CrossRef & OpenAlex</span>
        </div>

        {loading ? (
          <div className="space-y-4">
            {[1, 2, 3].map(i => (
              <div key={i} className="p-6 rounded-2xl bg-white dark:bg-[#1A1715] border border-[#E8E5E1] dark:border-[#38322D] animate-pulse space-y-3">
                <div className="h-5 bg-gray-200 dark:bg-gray-800 rounded w-3/4" />
                <div className="h-4 bg-gray-100 dark:bg-gray-800 rounded w-1/2" />
                <div className="h-12 bg-gray-50 dark:bg-gray-900 rounded w-full" />
              </div>
            ))}
          </div>
        ) : papers.length === 0 ? (
          <div className="p-12 text-center rounded-2xl bg-white dark:bg-[#1A1715] border border-[#E8E5E1] dark:border-[#38322D]">
            <BookOpen className="w-10 h-10 text-[#A8A29E] mx-auto mb-3" />
            <div className="text-base font-semibold text-[#1C1917] dark:text-[#FAF9F8]">No papers found</div>
            <div className="text-xs text-[#78716C] mt-1">Try broadening your search query or selecting All Sources.</div>
          </div>
        ) : (
          papers.map((paper, idx) => (
            <div
              key={idx}
              className="p-5 rounded-2xl bg-white dark:bg-[#1A1715] border border-[#E8E5E1] dark:border-[#38322D] shadow-sm hover:border-[#FD7C47]/50 card-hover-paper space-y-3"
            >
              {/* Paper Title & External Link */}
              <div className="flex items-start justify-between gap-4">
                <a
                  href={paper.url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="text-base font-semibold text-[#1C1917] dark:text-[#FAF9F8] hover:text-[#FD7C47] transition-colors leading-snug group flex items-start gap-1.5"
                >
                  <span>{paper.title}</span>
                  <ExternalLink className="w-3.5 h-3.5 opacity-0 group-hover:opacity-100 transition-opacity shrink-0 mt-1 text-[#FD7C47]" />
                </a>

                {/* Citation Count Badge */}
                {paper.citation_count !== undefined && paper.citation_count > 0 && (
                  <span className="px-2.5 py-1 rounded-full bg-[#FD7C47]/10 text-[#FD7C47] text-xs font-semibold shrink-0 border border-[#FD7C47]/20">
                    📊 {paper.citation_count.toLocaleString()} citations
                  </span>
                )}
              </div>

              {/* Author Pills & Metadata */}
              <div className="flex flex-wrap items-center gap-2 text-xs text-[#78716C] dark:text-[#A8A29E]">
                {paper.authors?.slice(0, 4).map((author, aIdx) => (
                  <span key={aIdx} className="px-2 py-0.5 rounded-md bg-[#FAF9F8] dark:bg-[#24201D] border border-[#E8E5E1] dark:border-[#2C2723]">
                    {author}
                  </span>
                ))}
                {paper.authors && paper.authors.length > 4 && (
                  <span>+{paper.authors.length - 4} more</span>
                )}
                {paper.year && <span>• 📅 {paper.year}</span>}
                {paper.venue && <span>• 🏛️ <i>{paper.venue}</i></span>}
                <span className="uppercase text-[10px] font-bold px-1.5 py-0.5 rounded bg-gray-100 dark:bg-gray-800 text-gray-600 dark:text-gray-400">
                  {paper.source}
                </span>
              </div>

              {/* Abstract */}
              <p className="text-xs text-[#57534E] dark:text-[#D6D3D1] leading-relaxed line-clamp-3">
                {paper.abstract || 'No abstract text available for this paper.'}
              </p>

              {/* Actions Footer */}
              <div className="pt-2 border-t border-[#F5F3F0] dark:border-[#24201D] flex flex-wrap items-center justify-between gap-2">
                <div className="flex items-center gap-2">
                  <button
                    onClick={() => handleSave(paper)}
                    className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium transition-colors ${
                      savedIds[paper.title]
                        ? 'bg-emerald-100 dark:bg-emerald-950/40 text-emerald-700 dark:text-emerald-400 border border-emerald-300'
                        : 'border border-[#E8E5E1] dark:border-[#38322D] text-[#57534E] dark:text-[#D6D3D1] hover:border-[#FD7C47] hover:text-[#FD7C47]'
                    }`}
                  >
                    {savedIds[paper.title] ? <Check className="w-3.5 h-3.5" /> : <BookmarkPlus className="w-3.5 h-3.5" />}
                    <span>{savedIds[paper.title] ? 'Saved to Library' : 'Save to Library'}</span>
                  </button>

                  <button
                    onClick={() => handleCiteCopy(paper)}
                    className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-[#E8E5E1] dark:border-[#38322D] text-xs font-medium text-[#57534E] dark:text-[#D6D3D1] hover:border-[#FD7C47] transition-colors"
                  >
                    <Quote className="w-3.5 h-3.5" />
                    <span>{copiedId === paper.title ? 'Copied!' : 'Cite'}</span>
                  </button>
                </div>

                <div className="flex items-center gap-2">
                  <button
                    onClick={() => onOpenPDFChat(paper.title)}
                    className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium text-[#78716C] hover:text-[#1C1917] hover:bg-[#F5F3F0] transition-colors"
                  >
                    <BookOpen className="w-3.5 h-3.5" />
                    <span>Chat with Paper</span>
                  </button>

                  <button
                    onClick={() => onLaunchDeepResearch(paper.title)}
                    className="flex items-center gap-1.5 px-3.5 py-1.5 rounded-lg bg-[#FD7C47] hover:bg-[#E86731] text-white text-xs font-medium shadow-sm transition-all hover:scale-[1.02]"
                  >
                    <Sparkles className="w-3.5 h-3.5" />
                    <span>Deep Research</span>
                  </button>
                </div>
              </div>
            </div>
          ))
        )}
      </div>

    </div>
  );
};
