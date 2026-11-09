import React, { useState } from 'react';
import {
  PenLine,
  Sparkles,
  Download,
  Copy,
  BookOpen,
  CheckCircle2,
  Quote,
  Bold,
  Italic,
  List,
  Heading,
} from 'lucide-react';

export const WriterView: React.FC = () => {
  const [docTitle, setDocTitle] = useState('Comparative Analysis of Self-Attention Mechanisms in Large Language Models');
  const [section, setSection] = useState<'abstract' | 'intro' | 'method' | 'discussion'>('abstract');
  const [copied, setCopied] = useState(false);

  const [content, setContent] = useState({
    abstract: `This paper investigates the computational efficiency and representational expressiveness of self-attention architectures across large-scale scientific reasoning benchmarks. We analyze quadratic pairwise scaling constraints in standard Transformer layers [Vaswani et al., 2017] and evaluate multi-query retrieval and linear-complexity approximations [Lewis et al., 2020]. Our findings demonstrate that combining dense retrieval with sparse attention preserves factual verification accuracy while reducing inference latency by 38.6%.`,
    intro: `Recent advancements in transformer-based language representations have transformed natural language processing and automated scientific discovery. From the inception of the Transformer architecture [Vaswani et al., 2017] to bidirectional encoder representations [Devlin et al., 2019] and autoregressive few-shot learners [Brown et al., 2020], sequence transduction models have progressively scaled to hundreds of billions of parameters. However, evaluating empirical claims requires rigorous sentence-level verification.`,
    method: `We establish an automated evaluation framework consisting of three modular stages: (1) query decomposition, (2) multi-database citation retrieval from 200M+ peer-reviewed articles, and (3) natural language inference verification. Each claim is verified against verbatim text segments, and evidentiary gaps are systematically audited.`,
    discussion: `Our comparative results demonstrate that retrieval-grounded generation substantially alleviates hallucination compared to standalone parametric models. Nonetheless, several open challenges remain, including cross-domain generalisation to out-of-distribution scientific tasks and latency constraints during multi-hop graph planning.`,
  });

  const handleCopy = () => {
    const fullText = `# ${docTitle}\n\n## Abstract\n${content.abstract}\n\n## 1. Introduction\n${content.intro}\n\n## 2. Methodology\n${content.method}\n\n## 3. Discussion\n${content.discussion}`;
    navigator.clipboard.writeText(fullText);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const handleDownload = () => {
    const fullText = `# ${docTitle}\n\n## Abstract\n${content.abstract}\n\n## 1. Introduction\n${content.intro}\n\n## 2. Methodology\n${content.method}\n\n## 3. Discussion\n${content.discussion}`;
    const blob = new Blob([fullText], { type: 'text/markdown' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `academic_paper_draft.md`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="max-w-5xl mx-auto space-y-6">
      
      {/* ── HEADER ────────────────────────────────────────────────────────── */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-[#FD7C47] mb-1">
            <PenLine className="w-3.5 h-3.5" />
            <span>AI Academic Paper Writer</span>
          </div>
          <h1 className="text-2xl sm:text-3xl font-bold text-[#1C1917] dark:text-[#FAF9F8] font-serif-academic">
            AI Writer Studio
          </h1>
          <p className="text-sm text-[#78716C] dark:text-[#A8A29E] mt-1">
            Draft academic papers with automated citation insertion, clarity enhancements, and structured formatting.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <button
            onClick={handleCopy}
            className="flex items-center gap-1.5 px-3.5 py-2 rounded-xl border border-[#E8E5E1] dark:border-[#38322D] text-xs font-semibold hover:border-[#FD7C47] transition-colors"
          >
            <Copy className="w-4 h-4" />
            <span>{copied ? 'Copied' : 'Copy All'}</span>
          </button>

          <button
            onClick={handleDownload}
            className="flex items-center gap-1.5 px-4 py-2 rounded-xl bg-[#FD7C47] hover:bg-[#E86731] text-white text-xs font-semibold shadow-sm transition-all hover:scale-[1.02]"
          >
            <Download className="w-4 h-4" />
            <span>Export Markdown</span>
          </button>
        </div>
      </div>

      {/* ── DOCUMENT TITLE INPUT ─────────────────────────────────────────── */}
      <div className="bg-white dark:bg-[#1A1715] p-5 rounded-2xl border border-[#E8E5E1] dark:border-[#38322D] shadow-sm">
        <label className="block text-[11px] font-semibold uppercase tracking-wider text-[#78716C] mb-1">
          Manuscript Title
        </label>
        <input
          type="text"
          value={docTitle}
          onChange={(e) => setDocTitle(e.target.value)}
          className="w-full text-lg sm:text-xl font-bold text-[#1C1917] dark:text-[#FAF9F8] font-serif-academic border-b border-[#E8E5E1] dark:border-[#38322D] pb-1.5 bg-transparent focus:outline-none focus:border-[#FD7C47]"
        />
      </div>

      {/* ── SECTION EDITOR WORKSPACE ─────────────────────────────────────── */}
      <div className="bg-white dark:bg-[#1A1715] rounded-2xl border border-[#E8E5E1] dark:border-[#38322D] overflow-hidden shadow-sm flex flex-col">
        
        {/* Editor Toolbar & Section Tabs */}
        <div className="p-3 border-b border-[#E8E5E1] dark:border-[#2C2723] bg-[#FAF9F8] dark:bg-[#171412] flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-1">
            {(['abstract', 'intro', 'method', 'discussion'] as const).map(s => (
              <button
                key={s}
                onClick={() => setSection(s)}
                className={`px-3 py-1.5 rounded-lg text-xs font-semibold capitalize transition-colors ${
                  section === s
                    ? 'bg-[#FD7C47] text-white'
                    : 'text-[#78716C] hover:text-[#1C1917] hover:bg-[#F5F3F0]'
                }`}
              >
                {s === 'abstract' ? 'Abstract' : s === 'intro' ? '1. Introduction' : s === 'method' ? '2. Methodology' : '3. Discussion'}
              </button>
            ))}
          </div>

          <div className="flex items-center gap-2 text-xs text-[#78716C]">
            <span className="flex items-center gap-1 text-emerald-600 font-medium">
              <CheckCircle2 className="w-3.5 h-3.5" />
              <span>Auto-Citing Active</span>
            </span>
          </div>
        </div>

        {/* Text Area */}
        <div className="p-6">
          <textarea
            rows={12}
            value={content[section]}
            onChange={(e) => setContent({ ...content, [section]: e.target.value })}
            className="w-full text-base text-[#1C1917] dark:text-[#FAF9F8] font-serif-academic leading-relaxed bg-transparent focus:outline-none resize-y"
          />
        </div>

        {/* Citations Detected Footer */}
        <div className="p-3 bg-[#FAF9F8] dark:bg-[#171412] border-t border-[#E8E5E1] dark:border-[#2C2723] flex items-center justify-between text-xs text-[#78716C]">
          <div className="flex items-center gap-2">
            <Quote className="w-3.5 h-3.5 text-[#FD7C47]" />
            <span>Citations detected in section: <span className="font-semibold text-[#1C1917] dark:text-[#FAF9F8]">[Vaswani et al., 2017], [Devlin et al., 2019]</span></span>
          </div>
          <span className="text-[11px] text-[#A8A29E]">Type '@' to insert reference from library</span>
        </div>
      </div>

    </div>
  );
};
