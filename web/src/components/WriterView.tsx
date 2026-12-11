import React, { useEffect, useMemo, useState } from 'react';
import { PenLine, Download, Copy, Save, Check, RotateCcw } from 'lucide-react';

type Section = 'abstract' | 'intro' | 'method' | 'discussion';
type DraftContent = Record<Section, string>;
type DraftState = { title: string; content: DraftContent; updatedAt: string };
const STORAGE_KEY = 'autonomous-research-agent:draft:v1';

const sectionLabels: Record<Section, string> = {
  abstract: 'Abstract',
  intro: '1. Introduction',
  method: '2. Methodology',
  discussion: '3. Discussion',
};
const emptyContent: DraftContent = { abstract: '', intro: '', method: '', discussion: '' };

function readDraft(): DraftState {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (raw) {
      const parsed = JSON.parse(raw) as Partial<DraftState>;
      return {
        title: typeof parsed.title === 'string' ? parsed.title : '',
        content: { ...emptyContent, ...(parsed.content || {}) },
        updatedAt: typeof parsed.updatedAt === 'string' ? parsed.updatedAt : '',
      };
    }
  } catch {
    // Ignore stale or malformed browser storage and start with a clean draft.
  }
  return { title: '', content: emptyContent, updatedAt: '' };
}

export const WriterView: React.FC = () => {
  const [initial] = useState(readDraft);
  const [docTitle, setDocTitle] = useState(initial.title);
  const [section, setSection] = useState<Section>('abstract');
  const [copied, setCopied] = useState(false);
  const [content, setContent] = useState<DraftContent>(initial.content);
  const [updatedAt, setUpdatedAt] = useState(initial.updatedAt);
  const [storageAvailable, setStorageAvailable] = useState(true);

  const fullText = useMemo(() => [
    `# ${docTitle.trim() || 'Untitled research draft'}`,
    ...(['abstract', 'intro', 'method', 'discussion'] as Section[]).map(
      (key) => `## ${sectionLabels[key]}\\n\\n${content[key]}`,
    ),
  ].join('\\n\\n'), [docTitle, content]);

  useEffect(() => {
    const timer = window.setTimeout(() => {
      const timestamp = new Date().toISOString();
      try {
        localStorage.setItem(STORAGE_KEY, JSON.stringify({ title: docTitle, content, updatedAt: timestamp }));
        setUpdatedAt(timestamp);
        setStorageAvailable(true);
      } catch {
        setStorageAvailable(false);
      }
    }, 450);
    return () => window.clearTimeout(timer);
  }, [docTitle, content]);

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(fullText);
      setCopied(true);
      window.setTimeout(() => setCopied(false), 2000);
    } catch {
      setCopied(false);
    }
  };

  const handleDownload = () => {
    const blob = new Blob([fullText], { type: 'text/markdown;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const anchor = document.createElement('a');
    anchor.href = url;
    anchor.download = 'research-draft.md';
    anchor.click();
    window.setTimeout(() => URL.revokeObjectURL(url), 1000);
  };

  const clearDraft = () => {
    if (!window.confirm('Clear this draft from this browser? This cannot be undone.')) return;
    setDocTitle('');
    setContent(emptyContent);
    localStorage.removeItem(STORAGE_KEY);
    setUpdatedAt('');
  };

  return (
    <div className="max-w-5xl mx-auto space-y-6 pb-10">
      <header className="flex flex-col sm:flex-row sm:items-end justify-between gap-4">
        <div>
          <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-[#2563EB] mb-1">
            <PenLine className="w-3.5 h-3.5" />
            <span>Writing workspace</span>
          </div>
          <h1 className="text-2xl sm:text-3xl font-bold text-[#0F172A]">Research Draft Editor</h1>
          <p className="text-sm text-[#64748B] mt-1 max-w-2xl">
            Build a structured manuscript and keep a local autosaved copy in this browser.
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <button onClick={clearDraft} className="inline-flex items-center gap-1.5 px-3 py-2 rounded-xl border border-[#E2E8F0] text-xs font-semibold text-[#64748B] hover:bg-[#F8FAFC]" title="Clear local draft">
            <RotateCcw className="w-4 h-4" /> Reset
          </button>
          <button onClick={() => void handleCopy()} className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl border border-[#CBD5E1] text-xs font-semibold hover:bg-[#F8FAFC]">
            <Copy className="w-4 h-4" /> {copied ? 'Copied' : 'Copy all'}
          </button>
          <button onClick={handleDownload} className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-[#2563EB] text-white text-xs font-semibold hover:bg-[#1D4ED8]">
            <Download className="w-4 h-4" /> Export Markdown
          </button>
        </div>
      </header>

      <div className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-[#BFDBFE] bg-[#EFF6FF] px-4 py-3 text-xs text-[#1E40AF]">
        <span className="inline-flex items-center gap-2"><Save className="w-4 h-4" /> Autosave is stored only in this browser, not in the cloud.</span>
        <span className="inline-flex items-center gap-1.5" role="status" aria-live="polite">
          {storageAvailable ? <Check className="w-3.5 h-3.5" /> : null}
          {storageAvailable ? (updatedAt ? `Saved ${new Date(updatedAt).toLocaleTimeString()}` : 'Saving changes…') : 'Browser storage unavailable — export your work.'}
        </span>
      </div>

      <section className="bg-white p-5 sm:p-6 rounded-2xl border border-[#E2E8F0] shadow-sm">
        <label htmlFor="draft-title" className="block text-xs font-semibold text-[#64748B] mb-2">Manuscript title</label>
        <input
          id="draft-title"
          type="text"
          value={docTitle}
          onChange={(event) => setDocTitle(event.target.value)}
          placeholder="Enter your research paper title"
          className="w-full text-lg font-semibold text-[#0F172A] border-b border-[#E2E8F0] pb-3 bg-transparent focus:outline-none focus:border-[#2563EB]"
        />
      </section>

      <section className="bg-white rounded-2xl border border-[#E2E8F0] shadow-sm overflow-hidden">
        <div className="p-3 border-b border-[#E2E8F0] bg-[#F8FAFC] flex flex-wrap gap-1" role="tablist" aria-label="Manuscript sections">
          {(['abstract', 'intro', 'method', 'discussion'] as Section[]).map((key) => (
            <button
              key={key}
              role="tab"
              id={`draft-tab-${key}`}
              aria-controls="draft-section"
              aria-selected={section === key}
              onClick={() => setSection(key)}
              className={`px-3 py-2 rounded-lg text-xs font-semibold transition-colors ${section === key ? 'bg-white text-[#1D4ED8] shadow-sm border border-[#DBEAFE]' : 'text-[#64748B] hover:bg-white'}`}
            >
              {sectionLabels[key]}
            </button>
          ))}
        </div>
        <div className="p-5 sm:p-7">
          <div className="flex items-center justify-between gap-3 mb-3">
            <h2 className="text-sm font-semibold text-[#0F172A]">{sectionLabels[section]}</h2>
            <span className="text-[11px] text-[#94A3B8] tabular-nums">{content[section].trim() ? content[section].trim().split(/\\s+/).length : 0} words</span>
          </div>
          <textarea
            id="draft-section"
            role="tabpanel"
            aria-labelledby={`draft-tab-${section}`}
            rows={18}
            value={content[section]}
            onChange={(event) => setContent((current) => ({ ...current, [section]: event.target.value }))}
            placeholder={`Write your ${sectionLabels[section].toLowerCase()} here…`}
            className="w-full text-sm text-[#0F172A] leading-8 bg-transparent focus:outline-none resize-y min-h-[320px] placeholder:text-[#94A3B8]"
          />
        </div>
        <div className="px-5 py-3 bg-[#F8FAFC] border-t border-[#E2E8F0] flex flex-wrap justify-between gap-2 text-xs text-[#64748B]">
          <span>Use Export Markdown to keep an independent backup.</span>
          <span>{fullText.length.toLocaleString()} characters</span>
        </div>
      </section>
    </div>
  );
};

export default WriterView;
