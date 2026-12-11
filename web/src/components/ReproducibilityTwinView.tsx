import React, { useEffect, useState } from 'react';
import {
  AlertTriangle,
  ArrowRight,
  ExternalLink,
  FileSearch,
  GitBranch,
  Microscope,
  RefreshCw,
  ShieldAlert,
} from 'lucide-react';
import {
  listPDFDocuments,
  runReproducibilityAudit,
  type PDFDocument,
  type ReproducibilityAudit,
  type ReproducibilityStatus,
} from '../api';

interface ReproducibilityTwinViewProps {
  onOpenDocumentAnalysis: () => void;
}

const statusLabels: Record<ReproducibilityStatus, string> = {
  matched: 'Match found',
  conflict: 'Possible conflict',
  missing_in_repo: 'Not found in code',
  needs_review: 'Needs review',
};

const statusClasses: Record<ReproducibilityStatus, string> = {
  matched: 'bg-emerald-50 text-emerald-700 border-emerald-200',
  conflict: 'bg-rose-50 text-rose-700 border-rose-200',
  missing_in_repo: 'bg-amber-50 text-amber-700 border-amber-200',
  needs_review: 'bg-sky-50 text-sky-700 border-sky-200',
};

export const ReproducibilityTwinView: React.FC<ReproducibilityTwinViewProps> = ({
  onOpenDocumentAnalysis,
}) => {
  const [documents, setDocuments] = useState<PDFDocument[]>([]);
  const [documentId, setDocumentId] = useState('');
  const [repositoryUrl, setRepositoryUrl] = useState('');
  const [audit, setAudit] = useState<ReproducibilityAudit | null>(null);
  const [loadingDocuments, setLoadingDocuments] = useState(true);
  const [running, setRunning] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    listPDFDocuments()
      .then((items) => {
        if (!active) return;
        setDocuments(items);
        if (items.length) setDocumentId(items[0].id);
      })
      .catch(() => {
        if (active) setError('Could not load your uploaded papers. Check that the backend is running.');
      })
      .finally(() => {
        if (active) setLoadingDocuments(false);
      });
    return () => { active = false; };
  }, []);

  const handleAudit = async (event: React.FormEvent) => {
    event.preventDefault();
    if (!documentId || !repositoryUrl.trim()) {
      setError('Choose an uploaded paper and enter a GitHub repository URL.');
      return;
    }
    setRunning(true);
    setError(null);
    setAudit(null);
    try {
      const result = await runReproducibilityAudit(documentId, repositoryUrl.trim());
      setAudit(result);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'The reproducibility audit failed.');
    } finally {
      setRunning(false);
    }
  };

  const selectedDocument = documents.find((item) => item.id === documentId);

  return (
    <div className="max-w-6xl mx-auto space-y-6 pb-12">
      <header className="space-y-2">
        <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-[#2563EB]">
          <Microscope className="w-4 h-4" />
          <span>Research Integrity Lab</span>
        </div>
        <h1 className="text-2xl sm:text-3xl font-bold text-[#0F172A]">Research Reproducibility Twin</h1>
        <p className="text-sm text-[#64748B] max-w-3xl">
          Compare the experimental settings reported in a paper with the configuration and training files in its public GitHub implementation.
          Every finding includes the paper excerpt and source-code location used by the audit.
        </p>
      </header>

      <section className="bg-white border border-[#E2E8F0] rounded-2xl p-5 sm:p-6 space-y-4">
        <div>
          <h2 className="text-base font-semibold text-[#0F172A]">Start a paper-to-code audit</h2>
          <p className="text-xs text-[#64748B] mt-1">Upload the PDF in Document Analysis first, then select it here.</p>
        </div>

        {loadingDocuments ? (
          <div className="flex items-center gap-2 text-sm text-[#64748B]"><RefreshCw className="w-4 h-4 animate-spin" /> Loading uploaded papers…</div>
        ) : documents.length === 0 ? (
          <div className="rounded-xl border border-dashed border-[#CBD5E1] bg-[#F8FAFC] p-5">
            <div className="flex items-start gap-3">
              <FileSearch className="w-5 h-5 text-[#64748B] mt-0.5" />
              <div className="flex-1">
                <p className="text-sm font-semibold text-[#0F172A]">No PDF papers found</p>
                <p className="text-xs text-[#64748B] mt-1">Upload a paper to the document workspace before running an audit.</p>
                <button onClick={onOpenDocumentAnalysis} className="inline-flex items-center gap-2 mt-3 text-xs font-semibold text-[#2563EB] hover:underline">
                  Open Document Analysis <ArrowRight className="w-3.5 h-3.5" />
                </button>
              </div>
            </div>
          </div>
        ) : (
          <form onSubmit={handleAudit} className="grid grid-cols-1 lg:grid-cols-2 gap-4">
            <label className="space-y-2">
              <span className="block text-xs font-semibold text-[#334155]">Research paper</span>
              <select
                value={documentId}
                onChange={(event) => setDocumentId(event.target.value)}
                className="w-full px-3 py-3 rounded-xl border border-[#CBD5E1] bg-white text-sm text-[#0F172A] focus:outline-none focus:border-[#2563EB]"
              >
                {documents.map((document) => (
                  <option key={document.id} value={document.id}>
                    {document.title || document.filename}
                  </option>
                ))}
              </select>
              {selectedDocument && (
                <span className="block text-[11px] text-[#64748B]">{selectedDocument.page_count} pages · {selectedDocument.filename}</span>
              )}
            </label>

            <label className="space-y-2">
              <span className="block text-xs font-semibold text-[#334155]">Public GitHub repository</span>
              <input
                type="url"
                value={repositoryUrl}
                onChange={(event) => setRepositoryUrl(event.target.value)}
                placeholder="https://github.com/owner/repository"
                required
                className="w-full px-3 py-3 rounded-xl border border-[#CBD5E1] bg-white text-sm text-[#0F172A] focus:outline-none focus:border-[#2563EB]"
              />
              <span className="block text-[11px] text-[#64748B]">Public repositories only. Paste the repository root URL.</span>
            </label>

            <div className="lg:col-span-2 flex flex-col sm:flex-row sm:items-center justify-between gap-3 pt-1">
              <p className="text-[11px] text-[#64748B]">Read-only inspection. Repository scripts are never executed.</p>
              <button
                type="submit"
                disabled={running || !documentId || !repositoryUrl.trim()}
                className="inline-flex items-center justify-center gap-2 px-5 py-3 rounded-xl bg-[#2563EB] text-white text-sm font-semibold hover:bg-[#1D4ED8] disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {running ? <RefreshCw className="w-4 h-4 animate-spin" /> : <GitBranch className="w-4 h-4" />}
                {running ? 'Inspecting paper and repository…' : 'Run reproducibility audit'}
              </button>
            </div>
          </form>
        )}

        {error && (
          <div role="alert" className="flex items-start gap-2 p-3 rounded-xl bg-rose-50 border border-rose-200 text-rose-700 text-xs">
            <AlertTriangle className="w-4 h-4 shrink-0 mt-0.5" />
            <span>{error}</span>
          </div>
        )}
      </section>

      {audit && (
        <div className="space-y-5">
          <section className="bg-white border border-[#E2E8F0] rounded-2xl p-5 space-y-3">
            <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-3">
              <div>
                <p className="text-[11px] font-semibold uppercase tracking-wider text-[#64748B]">Audit result</p>
                <h2 className="text-lg font-bold text-[#0F172A] mt-1">{audit.repository.name}</h2>
                <p className="text-xs text-[#64748B] mt-1">{audit.paper.title}</p>
              </div>
              <a href={audit.repository.html_url} target="_blank" rel="noopener noreferrer" className="inline-flex items-center gap-1 text-xs font-semibold text-[#2563EB] hover:underline">
                View repository <ExternalLink className="w-3.5 h-3.5" />
              </a>
            </div>
            {audit.repository.description && <p className="text-xs text-[#64748B]">{audit.repository.description}</p>}
            <div className="flex flex-wrap gap-2 text-[11px] text-[#475569]">
              <span className="px-2 py-1 rounded-lg bg-[#F1F5F9]">Default branch: {audit.repository.default_branch}</span>
              <span className="px-2 py-1 rounded-lg bg-[#F1F5F9]">{audit.inspected_files.length} files inspected</span>
              <span className="px-2 py-1 rounded-lg bg-[#F1F5F9]">Static analysis · No code executed</span>
            </div>
            {audit.tree_truncated && (
              <p className="text-xs text-amber-700 flex items-center gap-2"><AlertTriangle className="w-4 h-4" /> GitHub marked the recursive file tree as truncated; the audit may not have inspected every candidate file.</p>
            )}
          </section>

          <section className="grid grid-cols-2 lg:grid-cols-4 gap-3">
            {([
              ['matched', 'Matches', 'text-emerald-700'],
              ['conflict', 'Possible conflicts', 'text-rose-700'],
              ['missing_in_repo', 'Not found in code', 'text-amber-700'],
              ['needs_review', 'Needs review', 'text-sky-700'],
            ] as const).map(([key, label, color]) => (
              <div key={key} className="bg-white border border-[#E2E8F0] rounded-xl p-4">
                <p className={'text-2xl font-bold tabular-nums ' + color}>{audit.summary[key]}</p>
                <p className="text-[11px] text-[#64748B] mt-1">{label}</p>
              </div>
            ))}
          </section>

          <section className="space-y-3">
            <div>
              <h2 className="text-base font-semibold text-[#0F172A]">Experimental setting comparison</h2>
              <p className="text-xs text-[#64748B] mt-1">Findings below are based on text patterns, not a successful reproduction run.</p>
            </div>
            {audit.findings.length === 0 ? (
              <div className="bg-white border border-[#E2E8F0] rounded-xl p-6 text-sm text-[#64748B]">
                No supported model, dataset or training-setting patterns were detected in the extracted paper text.
                The paper may use different terminology or require better text extraction.
              </div>
            ) : audit.findings.map((finding) => (
              <article key={finding.field} className="bg-white border border-[#E2E8F0] rounded-2xl p-5 space-y-3">
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                  <h3 className="text-sm font-semibold text-[#0F172A]">{finding.label}</h3>
                  <span className={'self-start px-2.5 py-1 rounded-full border text-[10px] font-semibold ' + statusClasses[finding.status]}>
                    {statusLabels[finding.status]}
                  </span>
                </div>
                <p className="text-xs text-[#64748B]">{finding.explanation}</p>
                <div className="grid grid-cols-1 lg:grid-cols-2 gap-3">
                  <div className="rounded-xl bg-[#F8FAFC] border border-[#E2E8F0] p-3 space-y-2">
                    <p className="text-[10px] font-bold uppercase tracking-wider text-[#64748B]">Paper evidence</p>
                    {finding.paper_values.map((item, index) => (
                      <div key={item.value + '-' + index} className="space-y-1">
                        <p className="text-xs font-semibold text-[#0F172A]">{item.value}</p>
                        <p className="text-[11px] leading-relaxed text-[#64748B]">{item.excerpt}</p>
                      </div>
                    ))}
                  </div>
                  <div className="rounded-xl bg-[#F8FAFC] border border-[#E2E8F0] p-3 space-y-2">
                    <p className="text-[10px] font-bold uppercase tracking-wider text-[#64748B]">Repository evidence</p>
                    {finding.repository_values.length ? finding.repository_values.map((item, index) => (
                      <div key={item.value + '-' + index} className="space-y-1">
                        <p className="text-xs font-semibold text-[#0F172A]">{item.value}</p>
                        <p className="text-[11px] leading-relaxed text-[#64748B] break-words">{item.excerpt}</p>
                      </div>
                    )) : <p className="text-xs text-[#94A3B8]">No matching setting found in the inspected files.</p>}
                  </div>
                </div>
              </article>
            ))}
          </section>

          <section className="bg-[#F8FAFC] border border-[#E2E8F0] rounded-2xl p-5 space-y-3">
            <div className="flex items-center gap-2 text-sm font-semibold text-[#0F172A]">
              <ShieldAlert className="w-4 h-4 text-[#64748B]" /> Audit scope and limitations
            </div>
            <ul className="space-y-2 list-disc pl-5 text-xs text-[#64748B]">
              {audit.limitations.map((item) => <li key={item}>{item}</li>)}
            </ul>
            <div className="pt-2 border-t border-[#E2E8F0]">
              <p className="text-[10px] font-semibold uppercase tracking-wider text-[#64748B] mb-2">Files inspected</p>
              <div className="flex flex-wrap gap-2">
                {audit.inspected_files.map((path) => (
                  <code key={path} className="px-2 py-1 rounded-md bg-white border border-[#E2E8F0] text-[10px] text-[#475569]">{path}</code>
                ))}
              </div>
            </div>
          </section>
        </div>
      )}
    </div>
  );
};

export default ReproducibilityTwinView;
