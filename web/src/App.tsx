import React, { useState, useEffect } from 'react';
import { Navbar } from './components/Navbar';
import { Sidebar } from './components/Sidebar';
import { LandingPage } from './components/LandingPage';
import { ResearchAgentView } from './components/ResearchAgentView';
import { AISearchView } from './components/AISearchView';
import { PDFChatView } from './components/PDFChatView';
import { ExtractDataView } from './components/ExtractDataView';
import { LiteratureReviewView } from './components/LiteratureReviewView';
import { WriterView } from './components/WriterView';
import { ReferenceManagerView } from './components/ReferenceManagerView';
import { AnalyticsView } from './components/AnalyticsView';
import { checkBackendHealth } from './api';

export function App() {
  const [currentView, setCurrentView] = useState<string>('dashboard');
  const [sidebarCollapsed, setSidebarCollapsed] = useState<boolean>(false);
  const [mockMode, setMockMode] = useState<boolean>(false);
  const [backendOnline, setBackendOnline] = useState<boolean>(true);
  const [researchQuery, setResearchQuery] = useState<string>('');
  const [toastMessage, setToastMessage] = useState<string | null>(null);

  useEffect(() => {
    const probe = async () => {
      const ok = await checkBackendHealth();
      setBackendOnline(ok);
      if (!ok) {
        setMockMode(true);
      }
    };
    probe();
    const interval = setInterval(probe, 15000);
    return () => clearInterval(interval);
  }, []);

  const showToast = (msg: string) => {
    setToastMessage(msg);
    setTimeout(() => setToastMessage(null), 3000);
  };

  const handleStartResearchFromLanding = (query: string) => {
    setResearchQuery(query);
    setCurrentView('deep-research');
  };

  const handleLaunchDeepResearchFromSearch = (topic: string) => {
    setResearchQuery(topic);
    setCurrentView('deep-research');
    showToast(`Launching Deep Research on: ${topic.slice(0, 40)}…`);
  };

  const handleOpenPDFChat = (paperTitle: string) => {
    setCurrentView('pdf');
    showToast(`Loaded ${paperTitle.slice(0, 35)} in PDF Reader`);
  };

  return (
    <div className="min-h-screen bg-[#F8FAFC] text-[#0F172A] flex flex-col font-sans">
      
      {/* ── TOP HEADER / APP BAR (Matching Reference) ────────────────────── */}
      <Navbar
        currentView={currentView}
        onNavigate={setCurrentView}
        mockMode={mockMode}
        onToggleMock={() => setMockMode(!mockMode)}
        backendOnline={backendOnline}
      />

      {/* ── MAIN WORKSPACE (SIDEBAR + CONTENT) ────────────────────────────── */}
      <div className="flex-1 flex overflow-hidden">
        
        {/* Workspace Sidebar with 18 Items */}
        <Sidebar
          currentView={currentView}
          onNavigate={setCurrentView}
          collapsed={sidebarCollapsed}
          onToggleCollapse={() => setSidebarCollapsed(!sidebarCollapsed)}
        />

        {/* Dynamic Page Router */}
        <main className="flex-1 overflow-y-auto p-4 sm:p-6 lg:p-8">
          {(currentView === 'dashboard' || currentView === 'landing') && (
            <LandingPage
              onNavigate={setCurrentView}
              onStartResearch={handleStartResearchFromLanding}
            />
          )}

          {(currentView === 'deep-research' || currentView === 'research-agent') && (
            <ResearchAgentView
              mockMode={mockMode}
              initialQuery={researchQuery}
              onSaveCitationSuccess={() => showToast('Saved evidence source to Citation Library')}
            />
          )}

          {(currentView === 'ai-search' || currentView === 'academic-finder') && (
            <AISearchView
              mockMode={mockMode}
              onLaunchDeepResearch={handleLaunchDeepResearchFromSearch}
              onOpenPDFChat={handleOpenPDFChat}
              onSaveCitationSuccess={() => showToast('Saved paper to Reference Library')}
            />
          )}

          {(currentView === 'pdf' || currentView === 'summarizer') && (
            <PDFChatView
              mockMode={mockMode}
            />
          )}

          {(currentView === 'comparison' || currentView === 'extract-data') && (
            <ExtractDataView />
          )}

          {currentView === 'literature-review' && (
            <LiteratureReviewView
              mockMode={mockMode}
            />
          )}

          {currentView === 'writer' && (
            <WriterView />
          )}

          {(currentView === 'references' || currentView === 'library') && (
            <ReferenceManagerView />
          )}

          {(currentView === 'analytics' ||
            currentView === 'history' ||
            currentView === 'projects' ||
            currentView === 'knowledge-graph' ||
            currentView === 'verification' ||
            currentView === 'collaboration' ||
            currentView === 'settings') && (
            <AnalyticsView
              onSelectSession={(sid) => {
                setCurrentView('deep-research');
                showToast(`Loaded session: ${sid.slice(0, 12)}…`);
              }}
            />
          )}
        </main>
      </div>

      {/* ── TOAST NOTIFICATION ────────────────────────────────────────────── */}
      {toastMessage && (
        <div className="fixed bottom-5 right-5 z-50 bg-[#0F172A] text-white px-4 py-2.5 rounded-xl shadow-lg border border-[#334155] text-xs font-medium flex items-center gap-2 animate-in fade-in slide-in-from-bottom-2 duration-200">
          <span className="w-2 h-2 rounded-full bg-[#2563EB]" />
          <span>{toastMessage}</span>
        </div>
      )}

    </div>
  );
}

export default App;
