import React, { useState } from 'react';
import { ArrowRight, FileSearch, Library, ListChecks, Microscope, Sparkles } from 'lucide-react';

interface LandingPageProps {
  onNavigate: (view: string) => void;
  onStartResearch: (query: string) => void;
}

export const LandingPage: React.FC<LandingPageProps> = ({ onNavigate, onStartResearch }) => {
  const [query, setQuery] = useState('');

  const submit = (event: React.FormEvent) => {
    event.preventDefault();
    if (query.trim()) onStartResearch(query.trim());
  };

  const actions = [
    { id: 'research', title: 'Research workspace', description: 'Search academic sources or run an autonomous investigation.', icon: Sparkles },
    { id: 'pdf', title: 'Analyse a document', description: 'Upload a paper and ask questions about its contents.', icon: FileSearch },
    { id: 'literature-review', title: 'Build a literature review', description: 'Synthesize selected papers into a structured review.', icon: ListChecks },
    { id: 'references', title: 'Manage references', description: 'Save papers and export formatted citations.', icon: Library },
    { id: 'reproducibility', title: 'Audit reproducibility', description: 'Compare paper settings with a public GitHub implementation.', icon: Microscope },
  ];

  return (
    <div className="max-w-6xl mx-auto space-y-8 pb-12">
      <section className="pt-4 space-y-2">
        <p className="text-xs font-semibold uppercase tracking-wider text-[#2563EB]">Academic research workspace</p>
        <h1 className="text-3xl sm:text-4xl font-bold tracking-tight text-[#0F172A]">Turn research questions into evidence-backed reports.</h1>
        <p className="text-sm sm:text-base text-[#64748B] max-w-3xl">
          Discover scholarly work, investigate a topic, analyse papers and organize citations in one focused workspace.
        </p>
      </section>

      <section className="bg-white rounded-2xl border border-[#E2E8F0] p-5 sm:p-7 space-y-4">
        <div>
          <h2 className="text-lg font-semibold text-[#0F172A]">Start a research investigation</h2>
          <p className="text-sm text-[#64748B] mt-1">Describe the question you want the research agent to investigate.</p>
        </div>
        <form onSubmit={submit} className="flex flex-col sm:flex-row gap-3">
          <input
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            placeholder="e.g. Compare certified robustness methods for autonomous driving perception"
            className="flex-1 min-w-0 px-4 py-3 rounded-xl border border-[#CBD5E1] bg-[#F8FAFC] text-sm text-[#0F172A] focus:outline-none focus:border-[#2563EB] focus:ring-1 focus:ring-[#2563EB]"
          />
          <button
            type="submit"
            disabled={!query.trim()}
            className="inline-flex items-center justify-center gap-2 px-5 py-3 rounded-xl bg-[#2563EB] text-white text-sm font-semibold hover:bg-[#1D4ED8] disabled:opacity-50 disabled:cursor-not-allowed"
          >
            Start research <ArrowRight className="w-4 h-4" />
          </button>
        </form>
      </section>

      <section className="space-y-3">
        <div>
          <h2 className="text-lg font-semibold text-[#0F172A]">Research tools</h2>
          <p className="text-sm text-[#64748B]">Choose the next step in your research workflow.</p>
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          {actions.map((action) => {
            const Icon = action.icon;
            return (
              <button
                key={action.id}
                onClick={() => onNavigate(action.id)}
                className="text-left bg-white border border-[#E2E8F0] rounded-2xl p-5 hover:border-[#93C5FD] hover:shadow-sm transition-all"
              >
                <div className="w-10 h-10 rounded-xl bg-[#EFF6FF] text-[#2563EB] flex items-center justify-center mb-4">
                  <Icon className="w-5 h-5" />
                </div>
                <div className="flex items-center justify-between gap-3">
                  <h3 className="text-sm font-semibold text-[#0F172A]">{action.title}</h3>
                  <ArrowRight className="w-4 h-4 text-[#94A3B8]" />
                </div>
                <p className="text-xs text-[#64748B] mt-2 leading-relaxed">{action.description}</p>
              </button>
            );
          })}
        </div>
      </section>
    </div>
  );
};

export default LandingPage;
