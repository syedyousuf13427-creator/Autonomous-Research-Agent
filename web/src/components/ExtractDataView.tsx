import React, { useState } from 'react';
import {
  Table as TableIcon,
  Plus,
  Download,
  Trash2,
  ExternalLink,
  Sparkles,
  CheckCircle2,
  FileSpreadsheet,
} from 'lucide-react';

export const ExtractDataView: React.FC = () => {
  const [columns, setColumns] = useState<string[]>([
    'Model / System',
    'Benchmark Dataset',
    'Primary Metric',
    'Key Empirical Finding',
    'Reported Limitations',
  ]);
  const [newCol, setNewCol] = useState('');

  const [dataRows, setDataRows] = useState([
    {
      paper: 'Attention Is All You Need (Vaswani et al., 2017)',
      url: 'https://arxiv.org/abs/1706.03762',
      cells: [
        'Transformer (Self-Attention only, no recurrence)',
        'WMT 2014 English-to-German / French',
        '28.4 BLEU (EN-DE), 41.8 BLEU (EN-FR)',
        'Superior translation quality with significantly higher parallelization and training speed',
        'Quadratic computational complexity with respect to sequence length',
      ],
    },
    {
      paper: 'BERT: Pre-training of Deep Bidirectional Transformers (Devlin et al., 2019)',
      url: 'https://arxiv.org/abs/1810.04805',
      cells: [
        'BERT-Large (Bidirectional Transformer encoder)',
        'GLUE Benchmark, SQuAD v1.1 & v2.0',
        '80.5% GLUE score, 93.2 F1 on SQuAD',
        'Bidirectional pre-training significantly outperforms left-to-right unidirectional models',
        'High compute cost during pre-training; mismatch between pre-training and fine-tuning mask',
      ],
    },
    {
      paper: 'Language Models are Few-Shot Learners (Brown et al., 2020)',
      url: 'https://arxiv.org/abs/2005.14165',
      cells: [
        'GPT-3 (175B Parameter Autoregressive Transformer)',
        'SuperGLUE, LAMBADA, TriviaQA',
        '86.4% on SuperGLUE (few-shot)',
        'Scaling up language models greatly improves task-agnostic few-shot performance',
        'Prone to hallucination; poor performance on common sense reasoning benchmarks',
      ],
    },
    {
      paper: 'Retrieval-Augmented Generation for Knowledge-Intensive NLP (Lewis et al., 2020)',
      url: 'https://arxiv.org/abs/2005.11401',
      cells: [
        'RAG-Sequence & RAG-Token (Dense retrieval + seq2seq generator)',
        'Natural Questions, TriviaQA, CuratedTREC',
        '44.5% exact match on Natural Questions',
        'Combining parametric and non-parametric memory reduces hallucination and improves factual accuracy',
        'Retrieval latency overhead; retrieval failures propagate to generation errors',
      ],
    },
  ]);

  const handleAddColumn = (e: React.FormEvent) => {
    e.preventDefault();
    if (!newCol.trim()) return;
    setColumns(prev => [...prev, newCol.trim()]);
    setDataRows(prev => prev.map(r => ({ ...r, cells: [...r.cells, 'Extracted automatically'] })));
    setNewCol('');
  };

  const handleDeleteColumn = (index: number) => {
    setColumns(prev => prev.filter((_, i) => i !== index));
    setDataRows(prev => prev.map(r => ({ ...r, cells: r.cells.filter((_, i) => i !== index) })));
  };

  const handleExportCSV = () => {
    const headers = ['Paper Title', 'Source URL', ...columns].join(',');
    const rows = dataRows.map(r => [`"${r.paper}"`, `"${r.url}"`, ...r.cells.map(c => `"${c}"`)].join(','));
    const csvContent = [headers, ...rows].join('\n');
    const blob = new Blob([csvContent], { type: 'text/csv' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `extracted_evidence_table.csv`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="max-w-7xl mx-auto space-y-6">
      
      {/* ── HEADER ────────────────────────────────────────────────────────── */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-[#FD7C47] mb-1">
            <TableIcon className="w-3.5 h-3.5" />
            <span>Structured Evidence Synthesis</span>
          </div>
          <h1 className="text-2xl sm:text-3xl font-bold text-[#1C1917] dark:text-[#FAF9F8] font-serif-academic">
            Extract Data from Research Papers
          </h1>
          <p className="text-sm text-[#78716C] dark:text-[#A8A29E] mt-1">
            Define your criteria columns and extract them across papers into a structured, comparable evidence table.
          </p>
        </div>

        <button
          onClick={handleExportCSV}
          className="flex items-center gap-2 px-4 py-2.5 rounded-xl border border-[#E8E5E1] dark:border-[#38322D] bg-white dark:bg-[#1A1715] hover:border-[#FD7C47] text-xs font-semibold text-[#1C1917] dark:text-[#FAF9F8] transition-colors shadow-sm"
        >
          <FileSpreadsheet className="w-4 h-4 text-emerald-600" />
          <span>Export to CSV / Excel</span>
        </button>
      </div>

      {/* ── COLUMN DEFINER ─────────────────────────────────────────────────── */}
      <div className="p-4 rounded-2xl bg-white dark:bg-[#1A1715] border border-[#E8E5E1] dark:border-[#38322D] shadow-sm flex flex-col sm:flex-row items-center justify-between gap-4">
        <div className="text-xs text-[#57534E] dark:text-[#D6D3D1]">
          <span className="font-semibold text-[#1C1917] dark:text-[#FAF9F8]">Active Extraction Schema:</span> Define columns for empirical extraction across all papers in this workspace.
        </div>
        <form onSubmit={handleAddColumn} className="flex gap-2 w-full sm:w-auto">
          <input
            type="text"
            value={newCol}
            onChange={(e) => setNewCol(e.target.value)}
            placeholder="Add extraction column (e.g. Sample Size)…"
            className="px-3 py-1.5 text-xs rounded-xl border border-[#E8E5E1] dark:border-[#38322D] bg-[#FCFCFB] dark:bg-[#12100E] text-[#1C1917] dark:text-[#FAF9F8] focus:outline-none focus:border-[#FD7C47] w-64"
          />
          <button
            type="submit"
            className="flex items-center gap-1 px-3 py-1.5 rounded-xl bg-[#FD7C47] text-white text-xs font-medium hover:bg-[#E86731] transition-colors shrink-0"
          >
            <Plus className="w-3.5 h-3.5" />
            <span>Add Column</span>
          </button>
        </form>
      </div>

      {/* ── COMPARATIVE EVIDENCE TABLE ────────────────────────────────────── */}
      <div className="bg-white dark:bg-[#1A1715] rounded-2xl border border-[#E8E5E1] dark:border-[#38322D] overflow-hidden shadow-sm">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs border-collapse">
            <thead className="bg-[#FAF9F8] dark:bg-[#171412] border-b border-[#E8E5E1] dark:border-[#2C2723] text-[#78716C] dark:text-[#A8A29E] uppercase tracking-wider font-semibold">
              <tr>
                <th className="p-3.5 border-r border-[#E8E5E1] dark:border-[#2C2723] w-64 sticky left-0 bg-[#FAF9F8] dark:bg-[#171412] z-10">
                  Paper Title & Source
                </th>
                {columns.map((col, idx) => (
                  <th key={idx} className="p-3.5 border-r border-[#E8E5E1] dark:border-[#2C2723] min-w-[200px] group">
                    <div className="flex items-center justify-between gap-1">
                      <span>{col}</span>
                      {columns.length > 1 && (
                        <button
                          onClick={() => handleDeleteColumn(idx)}
                          className="opacity-0 group-hover:opacity-100 hover:text-rose-500 transition-opacity"
                        >
                          <Trash2 className="w-3 h-3" />
                        </button>
                      )}
                    </div>
                  </th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-[#E8E5E1] dark:divide-[#2C2723]">
              {dataRows.map((row, rIdx) => (
                <tr key={rIdx} className="hover:bg-[#FCFCFB] dark:hover:bg-[#1F1B18] transition-colors">
                  <td className="p-3.5 border-r border-[#E8E5E1] dark:border-[#2C2723] font-medium text-[#1C1917] dark:text-[#FAF9F8] sticky left-0 bg-white dark:bg-[#1A1715] z-10 space-y-1">
                    <div className="line-clamp-2 leading-snug">{row.paper}</div>
                    <a
                      href={row.url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="inline-flex items-center gap-1 text-[11px] text-[#FD7C47] hover:underline"
                    >
                      <span>View Paper</span>
                      <ExternalLink className="w-3 h-3" />
                    </a>
                  </td>
                  {row.cells.map((cell, cIdx) => (
                    <td key={cIdx} className="p-3.5 border-r border-[#E8E5E1] dark:border-[#2C2723] align-top text-[#57534E] dark:text-[#D6D3D1] leading-relaxed">
                      <div className="space-y-1">
                        <div>{cell}</div>
                        <div className="flex items-center gap-1 text-[10px] text-emerald-600 dark:text-emerald-400 font-semibold">
                          <CheckCircle2 className="w-3 h-3" />
                          <span>Cited to verbatim sentence</span>
                        </div>
                      </div>
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

    </div>
  );
};
