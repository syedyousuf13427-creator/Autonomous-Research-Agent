import React, { useState } from 'react';
import { PenLine, Download, Copy } from 'lucide-react';

type Section = 'abstract' | 'intro' | 'method' | 'discussion';
type DraftContent = Record<Section, string>;

const sectionLabels: Record<Section, string> = {
  abstract: 'Abstract',
  intro: '1. Introduction',
  method: '2. Methodology',
  discussion: '3. Discussion',
};

export const WriterView: React.FC = () => {
  const [docTitle, setDocTitle] = useState('');
  const [section, setSection] = useState<Section>('abstract');
  const [copied, setCopied] = useState(false);
  const [content, setContent] = useState<DraftContent>({
    abstract: '',
    intro: '',
    method: '',
    discussion: '',
  });

  const fullText = [
    `# ${docTitle.trim() || 'Untitled research draft'}`,
    ...(['abstract', 'intro', 'method', 'discussion'] as Section[]).map(
      (key) => `## ${sectionLabels[key]}\n\n${content[key]}`,
    ),
  ].join('\n\n');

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
    URL.revokeObjectURL(url);
  };

  return (
    <div className="max-w-5xl mx-auto space-y-6">
      <header className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-[#2563EB] mb-1">
            <PenLine className="w-3.5 h-3.5" />
            <span>Local document editor</span>
          </div>
          <h1 className="text-2xl sm:text-3xl font-bold text-[#0F172A]">Research Draft Editor</h1>
          <p className="text-sm text-[#64748B] mt-1">
            Write and export a structured Markdown draft. AI generation, citation insertion and cloud saving are not connected yet.
          </p>
        </div>
        <div className="flex items-center gap-2">
          <button onClick={() => void handleCopy()} className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl border border-[#CBD5E1] text-xs font-semibold">
            <Copy className="w-4 h-4" /> {copied ? 'Copied' : 'Copy all'}
          </button>
          <button onClick={handleDownload} className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-[#2563EB] text-white text-xs font-semibold">
            <Download className="w-4 h-4" /> Export Markdown
          </button>
        </div>
      </header>

      <section className="bg-white p-5 rounded-2xl border border-[#E2E8F0]">
        <label htmlFor="draft-title" className="block text-xs font-semibold text-[#64748B] mb-2">Manuscript title</label>
        <input
          id="draft-title"
          type="text"
          value={docTitle}
          onChange={(event) => setDocTitle(event.target.value)}
          placeholder="Enter your research paper title"
          className="w-full text-lg font-semibold text-[#0F172A] border-b border-[#E2E8F0] pb-2 bg-transparent focus:outline-none focus:border-[#2563EB]"
        />
      </section>

      <section className="bg-white rounded-2xl border border-[#E2E8F0] overflow-hidden">
        <div className="p-3 border-b border-[#E2E8F0] bg-[#F8FAFC] flex flex-wrap gap-1">
          {(['abstract', 'intro', 'method', 'discussion'] as Section[]).map((key) => (
            <button
              key={key}
              onClick={() => setSection(key)}
              aria-pressed={section === key}
              className={`px-3 py-2 rounded-lg text-xs font-semibold ${section === key ? 'bg-[#EFF6FF] text-[#1D4ED8]' : 'text-[#64748B] hover:bg-white'}`}
            >
              {sectionLabels[key]}
            </button>
          ))}
        </div>
        <div className="p-5">
          <textarea
            rows={16}
            value={content[section]}
            onChange={(event) => setContent((current) => ({ ...current, [section]: event.target.value }))}
            placeholder={`Write your ${sectionLabels[section].toLowerCase()} here…`}
            className="w-full text-sm text-[#0F172A] leading-7 bg-transparent focus:outline-none resize-y"
          />
        </div>
        <div className="px-5 py-3 bg-[#F8FAFC] border-t border-[#E2E8F0] text-xs text-[#64748B]">
          Draft content stays in this browser session. Export your work before leaving this page.
        </div>
      </section>
    </div>
  );
};

export default WriterView;
