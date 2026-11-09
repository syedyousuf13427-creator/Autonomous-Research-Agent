import React from 'react';
import {
  LayoutDashboard,
  Search,
  FileSearch,
  Sparkles,
  BookOpen,
  FileText,
  ListChecks,
  SlidersHorizontal,
  FolderOpen,
  Bookmark,
  PenLine,
  FolderGit2,
  Share2,
  CheckCircle2,
  Clock,
  BarChart2,
  Users,
  Settings,
  ChevronLeft,
  ChevronRight,
  Shield,
} from 'lucide-react';

interface SidebarProps {
  currentView: string;
  onNavigate: (view: string) => void;
  collapsed: boolean;
  onToggleCollapse: () => void;
}

export const Sidebar: React.FC<SidebarProps> = ({
  currentView,
  onNavigate,
  collapsed,
  onToggleCollapse,
}) => {
  const navItems = [
    { id: 'dashboard', label: 'Dashboard', icon: LayoutDashboard },
    { id: 'ai-search', label: 'AI Research Search', icon: Search },
    { id: 'academic-finder', label: 'Academic Paper Finder', icon: FileSearch },
    { id: 'deep-research', label: 'Deep Research', icon: Sparkles },
    { id: 'pdf', label: 'Chat with PDF', icon: BookOpen },
    { id: 'summarizer', label: 'Paper Summarizer', icon: FileText },
    { id: 'literature-review', label: 'Literature Review', icon: ListChecks },
    { id: 'comparison', label: 'Paper Comparison', icon: SlidersHorizontal },
    { id: 'library', label: 'Research Library', icon: FolderOpen },
    { id: 'references', label: 'Reference Manager', icon: Bookmark },
    { id: 'writer', label: 'AI Writing Studio', icon: PenLine },
    { id: 'projects', label: 'Research Projects', icon: FolderGit2 },
    { id: 'knowledge-graph', label: 'Knowledge Graph', icon: Share2 },
    { id: 'verification', label: 'Citation Verification', icon: CheckCircle2 },
    { id: 'history', label: 'Research History', icon: Clock },
    { id: 'analytics', label: 'Analytics', icon: BarChart2 },
    { id: 'collaboration', label: 'Collaboration', icon: Users },
    { id: 'settings', label: 'Settings', icon: Settings },
  ];

  return (
    <aside
      className={`relative flex flex-col border-r border-[#E2E8F0] bg-white transition-all duration-200 z-30 select-none ${
        collapsed ? 'w-16' : 'w-64'
      }`}
    >
      {/* Brand Header */}
      <div className="p-3.5 border-b border-[#E2E8F0] flex items-center justify-between">
        {!collapsed && (
          <div className="flex items-center gap-2.5 overflow-hidden">
            <div className="w-8 h-8 rounded-lg bg-[#2563EB] flex items-center justify-center text-white shrink-0 shadow-sm shadow-[#2563EB]/30 font-bold text-sm">
              ✒️
            </div>
            <div className="truncate">
              <div className="text-sm font-bold text-[#0F172A] tracking-tight">
                ResearchAI
              </div>
              <div className="text-[10px] text-[#64748B] font-medium truncate">
                Autonomous Research Agent
              </div>
            </div>
          </div>
        )}
        <button
          onClick={onToggleCollapse}
          title={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}
          className="p-1 rounded-lg text-[#64748B] hover:text-[#0F172A] hover:bg-[#F1F5F9] mx-auto transition-colors"
        >
          {collapsed ? <ChevronRight className="w-4 h-4" /> : <ChevronLeft className="w-4 h-4" />}
        </button>
      </div>

      {/* Navigation Items */}
      <div className="flex-1 py-2 px-2 space-y-0.5 overflow-y-auto">
        {navItems.map((item) => {
          const Icon = item.icon;
          const isActive = currentView === item.id || (item.id === 'dashboard' && currentView === 'landing');
          return (
            <button
              key={item.id}
              onClick={() => onNavigate(item.id)}
              title={collapsed ? item.label : undefined}
              className={`w-full flex items-center gap-3 px-2.5 py-1.5 rounded-lg text-xs font-medium transition-all group ${
                isActive
                  ? 'bg-[#EFF6FF] text-[#2563EB] font-semibold'
                  : 'text-[#475569] hover:text-[#0F172A] hover:bg-[#F8FAFC]'
              }`}
            >
              <Icon
                className={`w-4 h-4 shrink-0 ${
                  isActive ? 'text-[#2563EB]' : 'text-[#64748B] group-hover:text-[#0F172A]'
                }`}
              />
              {!collapsed && (
                <span className="flex-1 text-left truncate">{item.label}</span>
              )}
            </button>
          );
        })}
      </div>

      {/* Storage & Free Plan Footer (Matching Reference) */}
      {!collapsed && (
        <div className="p-3 border-t border-[#E2E8F0] space-y-2.5">
          <div className="space-y-1">
            <div className="flex items-center justify-between text-[11px] font-semibold text-[#0F172A]">
              <span>Storage</span>
              <span className="text-[#64748B] font-normal">1.2 GB / 10 GB</span>
            </div>
            <div className="h-1.5 w-full bg-[#F1F5F9] rounded-full overflow-hidden">
              <div className="h-full bg-[#2563EB] rounded-full w-[12%]" />
            </div>
          </div>

          <div className="p-2.5 rounded-xl bg-gradient-to-br from-[#F8FAFC] to-[#EFF6FF] border border-[#BFDBFE]/60 text-center space-y-2">
            <div className="w-7 h-7 mx-auto rounded-lg bg-[#2563EB]/10 flex items-center justify-center text-[#2563EB]">
              <Shield className="w-4 h-4" />
            </div>
            <div>
              <div className="text-xs font-bold text-[#0F172A]">Free Plan</div>
              <div className="text-[10px] text-[#64748B]">Upgrade for more features</div>
            </div>
            <button
              onClick={() => alert('Academic Pro unlocked for your final-year major project!')}
              className="w-full py-1 text-xs font-semibold rounded-lg bg-white border border-[#E2E8F0] text-[#0F172A] hover:bg-[#F8FAFC] shadow-2xs transition-colors"
            >
              Upgrade
            </button>
          </div>
        </div>
      )}
    </aside>
  );
};
