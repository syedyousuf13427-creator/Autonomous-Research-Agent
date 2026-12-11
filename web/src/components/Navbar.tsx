import React from 'react';

interface NavbarProps {
  mockMode: boolean;
  onToggleMock: () => void;
  backendOnline: boolean;
}

export const Navbar: React.FC<NavbarProps> = ({
  mockMode,
  onToggleMock,
  backendOnline,
}) => (
  <header className="sticky top-0 z-40 bg-white border-b border-[#E2E8F0] px-4 sm:px-6 h-14 flex items-center justify-between gap-4">
    <div className="text-sm font-semibold text-[#0F172A]">Research Workspace</div>
    <div className="flex items-center gap-3">
      <button
        onClick={onToggleMock}
        aria-label={`Switch to ${mockMode ? 'live' : 'mock'} execution mode`}
        className="text-xs px-2.5 py-1.5 rounded-lg border border-[#E2E8F0] bg-white hover:bg-[#F8FAFC] text-[#475569] font-medium flex items-center gap-1.5"
        title="Toggle execution mode"
      >
        <span className={`w-2 h-2 rounded-full ${mockMode ? 'bg-amber-500' : 'bg-emerald-500'}`} />
        <span>{mockMode ? 'Mock mode' : 'Live mode'}</span>
      </button>
      <div
        className="flex items-center gap-1.5 text-xs text-[#64748B] px-2 py-1 rounded-lg bg-[#F8FAFC]"
        role="status"
        aria-live="polite"
        title={backendOnline ? 'FastAPI backend online' : 'FastAPI backend offline'}
      >
        <span className={`w-2 h-2 rounded-full ${backendOnline ? 'bg-emerald-500' : 'bg-rose-500'}`} />
        <span>{backendOnline ? 'API connected' : 'API offline'}</span>
      </div>
    </div>
  </header>
);

export default Navbar;
