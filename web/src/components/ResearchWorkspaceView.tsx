import React, { useState } from 'react';
import { Search, Sparkles } from 'lucide-react';
import { AISearchView } from './AISearchView';
import { ResearchAgentView } from './ResearchAgentView';

interface ResearchWorkspaceViewProps {
  mockMode: boolean;
  initialQuery: string;
  onLaunchDeepResearch: (topic: string) => void;
  onOpenPDFChat: (paperTitle: string) => void;
  onSaveCitationSuccess: () => void;
}

export const ResearchWorkspaceView: React.FC<ResearchWorkspaceViewProps> = ({
  mockMode,
  initialQuery,
  onLaunchDeepResearch,
  onOpenPDFChat,
  onSaveCitationSuccess,
}) => {
  const [activeTab, setActiveTab] = useState<'investigation' | 'discovery'>('investigation');

  return (
    <div className="max-w-7xl mx-auto">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 mb-6">
        <div>
          <p className="text-xs font-semibold uppercase tracking-wider text-[#2563EB]">Research workspace</p>
          <h1 className="text-2xl font-bold text-[#0F172A] mt-1">Discover and investigate</h1>
          <p className="text-sm text-[#64748B] mt-1">Find scholarly papers, then launch an autonomous evidence-based investigation.</p>
        </div>
        <div className="inline-flex p-1 rounded-xl border border-[#E2E8F0] bg-white self-start">
          <button
            onClick={() => setActiveTab('investigation')}
            aria-pressed={activeTab === 'investigation'}
            className={`inline-flex items-center gap-2 px-3 py-2 rounded-lg text-xs font-semibold ${activeTab === 'investigation' ? 'bg-[#EFF6FF] text-[#1D4ED8]' : 'text-[#64748B] hover:bg-[#F8FAFC]'}`}
          >
            <Sparkles className="w-4 h-4" /> Deep research
          </button>
          <button
            onClick={() => setActiveTab('discovery')}
            aria-pressed={activeTab === 'discovery'}
            className={`inline-flex items-center gap-2 px-3 py-2 rounded-lg text-xs font-semibold ${activeTab === 'discovery' ? 'bg-[#EFF6FF] text-[#1D4ED8]' : 'text-[#64748B] hover:bg-[#F8FAFC]'}`}
          >
            <Search className="w-4 h-4" /> Paper discovery
          </button>
        </div>
      </div>

      {activeTab === 'investigation' ? (
        <ResearchAgentView
          key={initialQuery}
          mockMode={mockMode}
          initialQuery={initialQuery}
          onSaveCitationSuccess={onSaveCitationSuccess}
        />
      ) : (
        <AISearchView
          mockMode={mockMode}
          onLaunchDeepResearch={onLaunchDeepResearch}
          onOpenPDFChat={onOpenPDFChat}
          onSaveCitationSuccess={onSaveCitationSuccess}
        />
      )}
    </div>
  );
};

export default ResearchWorkspaceView;
