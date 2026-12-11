import React, { useState, useEffect } from 'react';
import { Navbar } from './components/Navbar';
import { Sidebar } from './components/Sidebar';
import { LandingPage } from './components/LandingPage';
import { ResearchWorkspaceView } from './components/ResearchWorkspaceView';
import { PDFChatView } from './components/PDFChatView';
import { LiteratureReviewView } from './components/LiteratureReviewView';
import { WriterView } from './components/WriterView';
import { ReferenceManagerView } from './components/ReferenceManagerView';
import { ResearchLibraryView } from './components/ResearchLibraryView';
import { ReproducibilityTwinView } from './components/ReproducibilityTwinView';
import { checkBackendHealth, getBackendMockMode, getCurrentUser, logoutUser, type AuthUser } from './api';
import { AuthPage } from './components/AuthPage';

export function App() {
  const [currentView, setCurrentView] = useState<string>('dashboard');
  const [user, setUser] = useState<AuthUser | null>(null);
  const [authLoading, setAuthLoading] = useState<boolean>(true);
  const [sidebarCollapsed, setSidebarCollapsed] = useState<boolean>(false);
  const [mockMode, setMockMode] = useState<boolean>(false);
  const [backendOnline, setBackendOnline] = useState<boolean>(true);
  const [researchQuery, setResearchQuery] = useState<string>('');
  const [toastMessage, setToastMessage] = useState<string | null>(null);
  const [preselectedPaperTitle, setPreselectedPaperTitle] = useState<string>('');

  useEffect(() => {
    let active = true;
    void getCurrentUser().then((current) => { if (active) { setUser(current); setAuthLoading(false); } });
    const probe = async () => {
      const ok = await checkBackendHealth();
      if (!active) return;
      setBackendOnline(ok);
      if (!ok) setMockMode(true);
    };
    const loadExecutionMode = async () => {
      const configuredMockMode = await getBackendMockMode();
      if (!active) return;
      if (configuredMockMode === null) {
        setBackendOnline(false);
        setMockMode(true);
      } else {
        setBackendOnline(true);
        setMockMode(configuredMockMode);
      }
    };
    void loadExecutionMode();
    void probe();
    const interval = window.setInterval(() => void probe(), 15000);
    return () => {
      active = false;
      window.clearInterval(interval);
    };
  }, []);

  const handleLogout = async () => {
    try { await logoutUser(); } finally { setUser(null); setCurrentView('dashboard'); }
  };

  if (authLoading) return <div className="min-h-screen grid place-items-center bg-[#F8FAFC] text-sm text-[#64748B]">Loading your secure workspace…</div>;
  if (!user) return <AuthPage onAuthenticated={setUser} />;

  const showToast = (message: string) => {
    setToastMessage(message);
    window.setTimeout(() => setToastMessage(null), 3000);
  };

  const startResearch = (query: string) => {
    setResearchQuery(query);
    setCurrentView('research');
  };

  const handleOpenPDFChat = (paperTitle: string) => {
    setPreselectedPaperTitle(paperTitle);
    setCurrentView('pdf');
  };

  return (
    <div className="min-h-screen bg-[#F8FAFC] text-[#0F172A] flex flex-col font-sans">
      <Navbar
        mockMode={mockMode}
        onToggleMock={() => setMockMode((current) => !current)}
        backendOnline={backendOnline}
        user={user}
        onLogout={handleLogout}
      />

      <div className="flex-1 flex overflow-hidden">
        <Sidebar
          currentView={currentView}
          onNavigate={setCurrentView}
          collapsed={sidebarCollapsed}
          onToggleCollapse={() => setSidebarCollapsed((current) => !current)}
        />

        <main className="flex-1 overflow-y-auto p-4 sm:p-6 lg:p-8">
          {currentView === 'dashboard' && (
            <LandingPage onNavigate={setCurrentView} onStartResearch={startResearch} />
          )}

          {currentView === 'research' && (
            <ResearchWorkspaceView
              mockMode={mockMode}
              initialQuery={researchQuery}
              onLaunchDeepResearch={startResearch}
              onOpenPDFChat={handleOpenPDFChat}
              onSaveCitationSuccess={() => showToast('Saved source to Reference Library')}
            />
          )}

          {currentView === 'pdf' && <PDFChatView mockMode={mockMode} preselectedTitle={preselectedPaperTitle} />}

          {currentView === 'literature-review' && (
            <LiteratureReviewView mockMode={mockMode} />
          )}

          {currentView === 'writer' && <WriterView />}

          {currentView === 'references' && <ReferenceManagerView />}

          {currentView === 'reproducibility' && (
            <ReproducibilityTwinView onOpenDocumentAnalysis={() => setCurrentView('pdf')} />
          )}

          {currentView === 'research-library' && (
            <ResearchLibraryView
              onSelectSession={(query) => {
                setResearchQuery(query);
                setCurrentView('research');
                showToast('Research question loaded. Start a new investigation when ready.');
              }}
            />
          )}
        </main>
      </div>

      {toastMessage && (
        <div role="status" className="fixed bottom-5 right-5 z-50 bg-[#0F172A] text-white px-4 py-2.5 rounded-xl shadow-lg border border-[#334155] text-xs font-medium flex items-center gap-2">
          <span className="w-2 h-2 rounded-full bg-[#2563EB]" />
          <span>{toastMessage}</span>
        </div>
      )}
    </div>
  );
}

export default App;
