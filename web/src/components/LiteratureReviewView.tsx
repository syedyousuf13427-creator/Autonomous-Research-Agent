import React, { useState } from 'react';
import {
  ListChecks,
  Sparkles,
  RefreshCw,
  Copy,
  Download,
  BookOpen,
  CheckCircle2,
  AlertTriangle,
} from 'lucide-react';
import { generateLiteratureReview } from '../api';

interface LiteratureReviewViewProps {
  mockMode: boolean;
}

export const LiteratureReviewView: React.FC<LiteratureReviewViewProps> = ({ mockMode }) => {
  const [topic, setTopic] = useState('Architectural Evolution of Transformer Models in Natural Language Processing');
  const [style, setStyle] = useState<'thematic' | 'chronological' | 'methodological'>('thematic');
  const [loading, setLoading] = useState(false);
  const [reviewResult, setReviewResult] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [copied, setCopied] = useState(false);

  const selectedPapers = [
    {
      title: 'Attention Is All You Need',
      authors: ['Ashish Vaswani', 'Noam Shazeer', 'Niki Parmar'],
      year: 2017,
      abstract: 'We propose the Transformer, a model architecture eschewing recurrence and instead relying entirely on an attention mechanism to draw global dependencies.',
    },
    {
      title: 'BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding',
      authors: ['Jacob Devlin', 'Ming-Wei Chang', 'Kenton Lee'],
      year: 2019,
      abstract: 'BERT is designed to pre-train deep bidirectional representations from unlabeled text by jointly conditioning on both left and right context in all layers.',
    },
    {
      title: 'Language Models are Few-Shot Learners',
      authors: ['Tom B. Brown', 'Benjamin Mann', 'Nick Ryder'],
      year: 2020,
      abstract: 'We demonstrate that scaling up language models greatly improves task-agnostic, few-shot performance, achieving strong results on translation and question answering.',
    },
    {
      title: 'Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks',
      authors: ['Patrick Lewis', 'Ethan Perez', 'Aleksandra Piktus'],
      year: 2020,
      abstract: 'We explore a general-purpose fine-tuning recipe for retrieval-augmented generation (RAG) models which combine parametric and non-parametric memory.',
    },
  ];

  const handleGenerate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!topic.trim()) return;

    setLoading(true);
    setError(null);
    try {
      const res = await generateLiteratureReview(topic.trim(), selectedPapers, style, mockMode);
      setReviewResult(res.review_md);
    } catch (err: any) {
      setError(err.message || 'Failed to synthesize literature review');
    } finally {
      setLoading(false);
    }
  };

  const handleCopy = () => {
    if (!reviewResult) return;
    navigator.clipboard.writeText(reviewResult);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const handleDownload = () => {
    if (!reviewResult) return;
    const blob = new Blob([reviewResult], { type: 'text/markdown' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `literature_review_${style}.md`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="max-w-5xl mx-auto space-y-8">
      
      {/* ── HEADER ────────────────────────────────────────────────────────── */}
      <div>
        <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-[#FD7C47] mb-1">
          <ListChecks className="w-3.5 h-3.5" />
          <span>PRISMA-Aligned Evidence Synthesis</span>
        </div>
        <h1 className="text-2xl sm:text-3xl font-bold text-[#1C1917] dark:text-[#FAF9F8] font-serif-academic">
          Literature Review Generator
        </h1>
        <p className="text-sm text-[#78716C] dark:text-[#A8A29E] mt-1">
          Synthesize multiple empirical studies into a coherent, structured literature review with thematic sections and cited references.
        </p>
      </div>

      {/* ── GENERATOR SETUP ───────────────────────────────────────────────── */}
      <div className="bg-white dark:bg-[#1A1715] rounded-2xl p-6 border border-[#E8E5E1] dark:border-[#38322D] shadow-sm space-y-5">
        <form onSubmit={handleGenerate} className="space-y-4">
          <div>
            <label className="block text-xs font-semibold uppercase tracking-wider text-[#78716C] dark:text-[#A8A29E] mb-2">
              Review Topic / Scope
            </label>
            <input
              type="text"
              value={topic}
              onChange={(e) => setTopic(e.target.value)}
              placeholder="e.g. Architectural Evolution of Transformer Models in NLP…"
              className="w-full px-3.5 py-2.5 rounded-xl border border-[#E8E5E1] dark:border-[#38322D] bg-[#FCFCFB] dark:bg-[#12100E] text-sm text-[#1C1917] dark:text-[#FAF9F8] focus:outline-none focus:border-[#FD7C47]"
            />
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
            {[
              { id: 'thematic', label: 'Thematic Synthesis', desc: 'Clusters papers by conceptual themes & findings' },
              { id: 'chronological', label: 'Chronological Trajectory', desc: 'Traces architectural evolution over timeline' },
              { id: 'methodological', label: 'Methodological Comparison', desc: 'Compares benchmark datasets & architectures' },
            ].map((opt) => (
              <label
                key={opt.id}
                onClick={() => setStyle(opt.id as any)}
                className={`p-3 rounded-xl border text-xs cursor-pointer transition-all ${
                  style === opt.id
                    ? 'border-[#FD7C47] bg-[#FD7C47]/5 text-[#1C1917] dark:text-[#FAF9F8]'
                    : 'border-[#E8E5E1] dark:border-[#38322D] text-[#78716C]'
                }`}
              >
                <div className="font-semibold text-sm mb-1">{opt.label}</div>
                <div className="text-[11px] text-[#A8A29E]">{opt.desc}</div>
              </label>
            ))}
          </div>

          {/* Selected Papers Preview */}
          <div className="pt-2">
            <div className="text-xs font-semibold uppercase tracking-wider text-[#78716C] dark:text-[#A8A29E] mb-2 flex items-center justify-between">
              <span>Included Papers in Synthesis ({selectedPapers.length})</span>
              <span className="text-emerald-600 font-normal">All 4 papers loaded from active project</span>
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 text-xs">
              {selectedPapers.map((p, i) => (
                <div key={i} className="p-2.5 rounded-xl bg-[#FAF9F8] dark:bg-[#171412] border border-[#E8E5E1] dark:border-[#2C2723] flex items-start gap-2">
                  <CheckCircle2 className="w-3.5 h-3.5 text-emerald-500 shrink-0 mt-0.5" />
                  <div className="truncate">
                    <div className="font-medium text-[#1C1917] dark:text-[#FAF9F8] truncate">{p.title}</div>
                    <div className="text-[10px] text-[#A8A29E]">{p.authors[0]} et al. ({p.year})</div>
                  </div>
                </div>
              ))}
            </div>
          </div>

          <button
            type="submit"
            disabled={loading || !topic.trim()}
            className="w-full flex items-center justify-center gap-2 py-3 rounded-xl bg-[#FD7C47] hover:bg-[#E86731] text-white text-sm font-semibold shadow-sm shadow-[#FD7C47]/20 transition-all hover:scale-[1.01]"
          >
            {loading ? (
              <>
                <RefreshCw className="w-4 h-4 animate-spin" />
                <span>Synthesizing Empirical Evidence Across Papers…</span>
              </>
            ) : (
              <>
                <Sparkles className="w-4 h-4" />
                <span>Generate Literature Review</span>
              </>
            )}
          </button>
        </form>
      </div>

      {error && (
        <div className="p-4 rounded-xl bg-rose-50 border border-rose-200 text-rose-700 text-xs flex items-center gap-2">
          <AlertTriangle className="w-4 h-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {/* ── GENERATED REVIEW ──────────────────────────────────────────────── */}
      {reviewResult && (
        <div className="bg-white dark:bg-[#1A1715] rounded-2xl p-8 border border-[#E8E5E1] dark:border-[#38322D] shadow-sm space-y-6">
          <div className="flex items-center justify-between border-b border-[#E8E5E1] dark:border-[#2C2723] pb-4">
            <div className="text-xs text-[#78716C] dark:text-[#A8A29E] uppercase tracking-wider font-semibold">
              Structured Academic Synthesis • {style.toUpperCase()} FORMAT
            </div>
            <div className="flex items-center gap-2">
              <button
                onClick={handleCopy}
                className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-[#E8E5E1] dark:border-[#38322D] text-xs font-medium text-[#57534E] dark:text-[#D6D3D1] hover:border-[#FD7C47] transition-colors"
              >
                <Copy className="w-3.5 h-3.5" />
                <span>{copied ? 'Copied!' : 'Copy'}</span>
              </button>
              <button
                onClick={handleDownload}
                className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-[#FD7C47] text-white text-xs font-medium hover:bg-[#E86731] transition-colors shadow-sm"
              >
                <Download className="w-3.5 h-3.5" />
                <span>Download Markdown</span>
              </button>
            </div>
          </div>

          <div className="prose dark:prose-invert max-w-none font-serif-academic leading-relaxed space-y-4 text-[#1C1917] dark:text-[#FAF9F8]">
            {reviewResult.split('\n\n').map((para, idx) => {
              if (para.startsWith('# ')) {
                return <h1 key={idx} className="text-2xl sm:text-3xl font-bold mb-4 border-b pb-2">{para.replace('# ', '')}</h1>;
              }
              if (para.startsWith('## ')) {
                return <h2 key={idx} className="text-xl sm:text-2xl font-bold mt-6 mb-2 text-[#FD7C47]">{para.replace('## ', '')}</h2>;
              }
              if (para.startsWith('### ')) {
                return <h3 key={idx} className="text-lg font-semibold mt-4 mb-2">{para.replace('### ', '')}</h3>;
              }
              if (para.startsWith('- ')) {
                return (
                  <ul key={idx} className="list-disc pl-5 space-y-1 text-sm">
                    {para.split('\n').map((li, j) => (
                      <li key={j}>{li.replace('- ', '')}</li>
                    ))}
                  </ul>
                );
              }
              return <p key={idx} className="text-base text-[#44403C] dark:text-[#D6D3D1]">{para}</p>;
            })}
          </div>
        </div>
      )}

    </div>
  );
};
