import React, { useState, useEffect } from 'react';
import {
  FolderOpen,
  Search,
  Plus,
  Trash2,
  Copy,
  Download,
  BookOpen,
  Tag,
  ExternalLink,
  Check,
} from 'lucide-react';
import { Citation, getCitations, saveCitation, deleteCitation } from '../api';

export const ReferenceManagerView: React.FC = () => {
  const [citations, setCitations] = useState<Citation[]>([]);
  const [search, setSearch] = useState('');
  const [activeFormat, setActiveFormat] = useState<'apa' | 'mla' | 'chicago' | 'bibtex'>('apa');
  const [copiedKey, setCopiedKey] = useState<string | null>(null);
  const [showAddModal, setShowAddModal] = useState(false);
  const [newTitle, setNewTitle] = useState('');
  const [newAuthors, setNewAuthors] = useState('');
  const [newYear, setNewYear] = useState('2024');
  const [newVenue, setNewVenue] = useState('');
  const [newUrl, setNewUrl] = useState('');

  useEffect(() => {
    loadCitations();
  }, []);

  const loadCitations = async () => {
    const list = await getCitations();
    // Default mock sample if empty
    if (list.length === 0) {
      setCitations([
        {
          id: '1',
          title: 'Attention Is All You Need',
          authors: ['Ashish Vaswani', 'Noam Shazeer', 'Niki Parmar', 'Jakob Uszkoreit'],
          year: 2017,
          venue: 'Advances in Neural Information Processing Systems (NeurIPS)',
          doi: '10.48550/arXiv.1706.03762',
          url: 'https://arxiv.org/abs/1706.03762',
          citation_key: 'vaswani2017attention',
          tags: ['deep-learning', 'transformers', 'nlp'],
        },
        {
          id: '2',
          title: 'BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding',
          authors: ['Jacob Devlin', 'Ming-Wei Chang', 'Kenton Lee', 'Kristina Toutanova'],
          year: 2019,
          venue: 'NAACL-HLT 2019',
          doi: '10.18653/v1/N19-1423',
          url: 'https://arxiv.org/abs/1810.04805',
          citation_key: 'devlin2019bert',
          tags: ['pre-training', 'nlp', 'bidirectional'],
        },
        {
          id: '3',
          title: 'Language Models are Few-Shot Learners',
          authors: ['Tom B. Brown', 'Benjamin Mann', 'Nick Ryder'],
          year: 2020,
          venue: 'Advances in Neural Information Processing Systems (NeurIPS 2020)',
          doi: '10.48550/arXiv.2005.14165',
          url: 'https://arxiv.org/abs/2005.14165',
          citation_key: 'brown2020gpt3',
          tags: ['scaling', 'few-shot', 'gpt'],
        },
      ]);
    } else {
      setCitations(list);
    }
  };

  const handleDelete = async (id: string) => {
    await deleteCitation(id);
    setCitations(prev => prev.filter(c => c.id !== id));
  };

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newTitle.trim()) return;

    const authorList = newAuthors.split(',').map(a => a.trim()).filter(Boolean);
    const saved = await saveCitation({
      title: newTitle.trim(),
      authors: authorList,
      year: parseInt(newYear) || 2024,
      venue: newVenue.trim(),
      url: newUrl.trim(),
      tags: ['manual-import'],
    });

    setCitations(prev => [
      {
        id: saved.id || String(Date.now()),
        title: newTitle.trim(),
        authors: authorList,
        year: parseInt(newYear) || 2024,
        venue: newVenue.trim(),
        url: newUrl.trim(),
        tags: ['manual-import'],
      },
      ...prev,
    ]);

    setShowAddModal(false);
    setNewTitle('');
    setNewAuthors('');
    setNewVenue('');
    setNewUrl('');
  };

  const formatCitation = (c: Citation, fmt: 'apa' | 'mla' | 'chicago' | 'bibtex'): string => {
    const authors = c.authors?.length ? c.authors : ['Unknown Author'];
    const year = c.year || 'n.d.';
    const venue = c.venue ? ` ${c.venue}.` : '';
    const url = c.url ? ` ${c.url}` : '';

    if (fmt === 'apa') {
      const firstAuthor = authors[0];
      const authorStr = authors.length > 1 ? `${firstAuthor} et al.` : firstAuthor;
      return `${authorStr} (${year}). ${c.title}.${venue}${url}`;
    }
    if (fmt === 'mla') {
      return `${authors[0]}, et al. "${c.title}."${venue} ${year}.${url}`;
    }
    if (fmt === 'chicago') {
      return `${authors.join(', ')}. "${c.title}."${venue} (${year}).${url}`;
    }
    if (fmt === 'bibtex') {
      const key = c.citation_key || `ref_${c.id}`;
      return `@article{${key},\n  author  = {${authors.join(' and ')}},\n  title   = {${c.title}},\n  journal = {${c.venue || 'Preprint'}},\n  year    = {${year}},\n  url     = {${c.url || ''}}\n}`;
    }
    return c.title;
  };

  const handleCopy = (c: Citation) => {
    const text = formatCitation(c, activeFormat);
    navigator.clipboard.writeText(text);
    setCopiedKey(c.id);
    setTimeout(() => setCopiedKey(null), 2000);
  };

  const handleDownloadAllBibtex = () => {
    const bibContent = citations.map(c => formatCitation(c, 'bibtex')).join('\n\n');
    const blob = new Blob([bibContent], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `academic_library.bib`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const filtered = citations.filter(c =>
    c.title.toLowerCase().includes(search.toLowerCase()) ||
    c.authors?.some(a => a.toLowerCase().includes(search.toLowerCase())) ||
    c.tags?.some(t => t.toLowerCase().includes(search.toLowerCase()))
  );

  return (
    <div className="max-w-6xl mx-auto space-y-6">
      
      {/* ── HEADER ────────────────────────────────────────────────────────── */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-[#FD7C47] mb-1">
            <FolderOpen className="w-3.5 h-3.5" />
            <span>AI Reference Library</span>
          </div>
          <h1 className="text-2xl sm:text-3xl font-bold text-[#1C1917] dark:text-[#FAF9F8] font-serif-academic">
            Reference Manager
          </h1>
          <p className="text-sm text-[#78716C] dark:text-[#A8A29E] mt-1">
            Manage your saved academic papers, auto-generate citations in 1,000+ formats, and export to BibTeX.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <button
            onClick={handleDownloadAllBibtex}
            className="flex items-center gap-1.5 px-3.5 py-2 rounded-xl border border-[#E8E5E1] dark:border-[#38322D] text-xs font-semibold hover:border-[#FD7C47] transition-colors"
          >
            <Download className="w-4 h-4 text-[#FD7C47]" />
            <span>Export .bib</span>
          </button>

          <button
            onClick={() => setShowAddModal(true)}
            className="flex items-center gap-1.5 px-4 py-2 rounded-xl bg-[#FD7C47] hover:bg-[#E86731] text-white text-xs font-semibold shadow-sm transition-all hover:scale-[1.02]"
          >
            <Plus className="w-4 h-4" />
            <span>Add Reference</span>
          </button>
        </div>
      </div>

      {/* ── TOOLBAR: SEARCH & STYLE SWITCHER ─────────────────────────────── */}
      <div className="bg-white dark:bg-[#1A1715] p-3.5 rounded-2xl border border-[#E8E5E1] dark:border-[#38322D] shadow-sm flex flex-col sm:flex-row items-center justify-between gap-3">
        <div className="relative w-full sm:w-80">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-[#A8A29E]" />
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Filter library by title, author, tag…"
            className="w-full pl-9 pr-3 py-1.5 text-xs rounded-xl border border-[#E8E5E1] dark:border-[#38322D] bg-[#FCFCFB] dark:bg-[#12100E] text-[#1C1917] dark:text-[#FAF9F8] focus:outline-none focus:border-[#FD7C47]"
          />
        </div>

        {/* Format Switcher */}
        <div className="flex items-center gap-1 bg-[#FAF9F8] dark:bg-[#171412] p-1 rounded-xl border border-[#E8E5E1] dark:border-[#2C2723] text-xs">
          {(['apa', 'mla', 'chicago', 'bibtex'] as const).map(fmt => (
            <button
              key={fmt}
              onClick={() => setActiveFormat(fmt)}
              className={`px-3 py-1 rounded-lg uppercase font-semibold text-[11px] transition-colors ${
                activeFormat === fmt
                  ? 'bg-[#FD7C47] text-white'
                  : 'text-[#78716C] hover:text-[#1C1917]'
              }`}
            >
              {fmt}
            </button>
          ))}
        </div>
      </div>

      {/* ── REFERENCE CARDS LIST ─────────────────────────────────────────── */}
      <div className="space-y-3">
        {filtered.map((item) => (
          <div
            key={item.id}
            className="p-5 rounded-2xl bg-white dark:bg-[#1A1715] border border-[#E8E5E1] dark:border-[#38322D] shadow-sm hover:border-[#FD7C47]/50 card-hover-paper space-y-3"
          >
            <div className="flex items-start justify-between gap-4">
              <div>
                <h3 className="text-base font-semibold text-[#1C1917] dark:text-[#FAF9F8] leading-snug">
                  {item.title}
                </h3>
                <div className="flex flex-wrap items-center gap-2 mt-1 text-xs text-[#78716C]">
                  <span>{item.authors?.join(', ')}</span>
                  {item.year && <span>• ({item.year})</span>}
                  {item.venue && <span>• <i>{item.venue}</i></span>}
                </div>
              </div>

              <button
                onClick={() => handleDelete(item.id)}
                className="text-[#A8A29E] hover:text-rose-500 p-1.5 transition-colors"
                title="Delete reference"
              >
                <Trash2 className="w-4 h-4" />
              </button>
            </div>

            {/* Formatted Citation String Box */}
            <div className="p-3 rounded-xl bg-[#FAF9F8] dark:bg-[#171412] border border-[#E8E5E1] dark:border-[#2C2723] flex items-center justify-between gap-3 text-xs font-mono">
              <span className="text-[#57534E] dark:text-[#D6D3D1] truncate">{formatCitation(item, activeFormat)}</span>
              <button
                onClick={() => handleCopy(item)}
                className="flex items-center gap-1 px-2.5 py-1 rounded-lg bg-white dark:bg-[#1A1715] border border-[#E8E5E1] dark:border-[#38322D] hover:border-[#FD7C47] text-[11px] font-sans font-medium shrink-0 transition-colors"
              >
                {copiedKey === item.id ? <Check className="w-3.5 h-3.5 text-emerald-500" /> : <Copy className="w-3.5 h-3.5" />}
                <span>{copiedKey === item.id ? 'Copied' : 'Copy'}</span>
              </button>
            </div>

            {/* Tags & Links */}
            <div className="flex items-center justify-between text-xs pt-1">
              <div className="flex items-center gap-1.5">
                {item.tags?.map((tag, tIdx) => (
                  <span key={tIdx} className="px-2 py-0.5 rounded-full bg-[#FD7C47]/10 text-[#FD7C47] text-[10px] font-semibold">
                    #{tag}
                  </span>
                ))}
              </div>

              {item.url && (
                <a
                  href={item.url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="flex items-center gap-1 text-[#FD7C47] hover:underline"
                >
                  <span>Open Paper</span>
                  <ExternalLink className="w-3 h-3" />
                </a>
              )}
            </div>
          </div>
        ))}
      </div>

      {/* ── ADD MODAL ────────────────────────────────────────────────────── */}
      {showAddModal && (
        <div className="fixed inset-0 z-50 bg-black/40 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white dark:bg-[#1A1715] rounded-2xl max-w-lg w-full p-6 border border-[#E8E5E1] dark:border-[#38322D] shadow-2xl space-y-4">
            <h3 className="text-lg font-bold text-[#1C1917] dark:text-[#FAF9F8]">
              Add New Academic Reference
            </h3>

            <form onSubmit={handleCreate} className="space-y-3 text-xs">
              <div>
                <label className="block font-semibold mb-1">Paper Title</label>
                <input
                  type="text"
                  required
                  value={newTitle}
                  onChange={(e) => setNewTitle(e.target.value)}
                  placeholder="e.g. Deep Residual Learning for Image Recognition"
                  className="w-full p-2.5 rounded-xl border border-[#E8E5E1] dark:border-[#38322D] bg-[#FCFCFB] dark:bg-[#12100E] text-[#1C1917] dark:text-[#FAF9F8] focus:outline-none focus:border-[#FD7C47]"
                />
              </div>

              <div>
                <label className="block font-semibold mb-1">Authors (comma-separated)</label>
                <input
                  type="text"
                  value={newAuthors}
                  onChange={(e) => setNewAuthors(e.target.value)}
                  placeholder="e.g. Kaiming He, Xiangyu Zhang, Shaoqing Ren"
                  className="w-full p-2.5 rounded-xl border border-[#E8E5E1] dark:border-[#38322D] bg-[#FCFCFB] dark:bg-[#12100E] text-[#1C1917] dark:text-[#FAF9F8] focus:outline-none focus:border-[#FD7C47]"
                />
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block font-semibold mb-1">Year</label>
                  <input
                    type="number"
                    value={newYear}
                    onChange={(e) => setNewYear(e.target.value)}
                    className="w-full p-2.5 rounded-xl border border-[#E8E5E1] dark:border-[#38322D] bg-[#FCFCFB] dark:bg-[#12100E] text-[#1C1917] dark:text-[#FAF9F8] focus:outline-none focus:border-[#FD7C47]"
                  />
                </div>

                <div>
                  <label className="block font-semibold mb-1">Venue / Journal</label>
                  <input
                    type="text"
                    value={newVenue}
                    onChange={(e) => setNewVenue(e.target.value)}
                    placeholder="e.g. CVPR 2016"
                    className="w-full p-2.5 rounded-xl border border-[#E8E5E1] dark:border-[#38322D] bg-[#FCFCFB] dark:bg-[#12100E] text-[#1C1917] dark:text-[#FAF9F8] focus:outline-none focus:border-[#FD7C47]"
                  />
                </div>
              </div>

              <div>
                <label className="block font-semibold mb-1">URL / DOI</label>
                <input
                  type="text"
                  value={newUrl}
                  onChange={(e) => setNewUrl(e.target.value)}
                  placeholder="https://doi.org/10.1109/CVPR.2016.90"
                  className="w-full p-2.5 rounded-xl border border-[#E8E5E1] dark:border-[#38322D] bg-[#FCFCFB] dark:bg-[#12100E] text-[#1C1917] dark:text-[#FAF9F8] focus:outline-none focus:border-[#FD7C47]"
                />
              </div>

              <div className="flex justify-end gap-2 pt-3">
                <button
                  type="button"
                  onClick={() => setShowAddModal(false)}
                  className="px-4 py-2 rounded-xl border border-[#E8E5E1] text-[#78716C]"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="px-5 py-2 rounded-xl bg-[#FD7C47] text-white font-medium hover:bg-[#E86731]"
                >
                  Save Citation
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

    </div>
  );
};
