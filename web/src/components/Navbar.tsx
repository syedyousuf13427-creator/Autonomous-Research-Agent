import React from 'react';
import { Search, Bell } from 'lucide-react';

interface NavbarProps {
  currentView: string;
  onNavigate: (view: string) => void;
  mockMode: boolean;
  onToggleMock: () => void;
  backendOnline: boolean;
}

export const Navbar: React.FC<NavbarProps> = ({
  mockMode,
  onToggleMock,
  backendOnline,
}) => {
  return (
    <header className="sticky top-0 z-40 bg-white border-b border-[#E2E8F0] px-4 sm:px-6 h-14 flex items-center justify-between gap-4">
      {/* Search Input Bar */}
      <div className="flex-1 max-w-2xl">
        <div className="relative flex items-center">
          <Search className="w-4 h-4 text-[#94A3B8] absolute left-3 pointer-events-none" />
          <input
            type="text"
            placeholder="Search papers, topics, authors, or ask a research question..."
            className="w-full pl-9 pr-4 py-1.5 rounded-xl border border-[#E2E8F0] bg-[#F8FAFC] text-xs sm:text-sm text-[#0F172A] placeholder-[#94A3B8] focus:outline-none focus:border-[#2563EB] focus:bg-white focus:ring-1 focus:ring-[#2563EB] transition-colors"
          />
        </div>
      </div>

      {/* Right User Actions Area */}
      <div className="flex items-center gap-3">
        {/* Mock/Live Mode Toggle */}
        <button
          onClick={onToggleMock}
          className="text-xs px-2.5 py-1 rounded-lg border border-[#E2E8F0] bg-white hover:bg-[#F8FAFC] text-[#475569] font-medium hidden sm:flex items-center gap-1.5"
          title="Toggle execution mode"
        >
          <span className={`w-2 h-2 rounded-full ${mockMode ? 'bg-amber-500' : 'bg-emerald-500'}`} />
          <span>{mockMode ? 'Mock' : 'Live'}</span>
        </button>

        {/* Backend Connectivity Status Dot */}
        <div
          className="hidden md:flex items-center gap-1.5 text-xs text-[#64748B] px-2 py-1 rounded-lg bg-[#F8FAFC]"
          title={backendOnline ? 'FastAPI Backend Online' : 'FastAPI Backend Offline'}
        >
          <span className={`w-2 h-2 rounded-full ${backendOnline ? 'bg-emerald-500 animate-pulse' : 'bg-rose-500'}`} />
          <span className="text-[11px]">{backendOnline ? 'API Connected' : 'Offline'}</span>
        </div>

        {/* Notification Bell */}
        <button className="w-8 h-8 rounded-full border border-[#E2E8F0] bg-white flex items-center justify-center text-[#64748B] hover:text-[#0F172A] relative hover:bg-[#F8FAFC] transition-colors">
          <Bell className="w-4 h-4" />
          <span className="w-1.5 h-1.5 rounded-full bg-[#2563EB] absolute top-2 right-2" />
        </button>

        {/* User Profile Pill (Matching Screenshot: SY / Syed Yousuf / Student) */}
        <div className="flex items-center gap-2 pl-1 pr-3 py-1 rounded-full border border-[#E2E8F0] bg-white hover:bg-[#F8FAFC] cursor-pointer transition-colors">
          <div className="w-7 h-7 rounded-full bg-[#4F46E5] text-white flex items-center justify-center text-xs font-semibold">
            SY
          </div>
          <div className="text-left leading-tight hidden sm:block">
            <div className="text-xs font-semibold text-[#0F172A]">Syed Yousuf</div>
            <div className="text-[10px] text-[#64748B]">Student</div>
          </div>
        </div>
      </div>
    </header>
  );
};
