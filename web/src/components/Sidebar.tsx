import React from 'react';
import {
  LayoutDashboard,
  Sparkles,
  FileSearch,
  ListChecks,
  PenLine,
  Library,
  FolderOpen,
  Microscope,
  ChevronLeft,
  ChevronRight,
} from 'lucide-react';

interface SidebarProps {
  currentView: string;
  onNavigate: (view: string) => void;
  collapsed: boolean;
  onToggleCollapse: () => void;
}

const navItems = [
  { id: 'dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { id: 'research', label: 'Research Workspace', icon: Sparkles },
  { id: 'pdf', label: 'Document Analysis', icon: FileSearch },
  { id: 'literature-review', label: 'Literature Review', icon: ListChecks },
  { id: 'writer', label: 'Draft Editor', icon: PenLine },
  { id: 'references', label: 'Reference Library', icon: Library },
  { id: 'research-library', label: 'Research Library', icon: FolderOpen },
  { id: 'reproducibility', label: 'Reproducibility Twin', icon: Microscope },
];

export const Sidebar: React.FC<SidebarProps> = ({
  currentView,
  onNavigate,
  collapsed,
  onToggleCollapse,
}) => (
  <aside
    className={`relative flex flex-col border-r border-[#E2E8F0] bg-white transition-all duration-200 z-30 select-none ${
      collapsed ? 'w-16' : 'w-64'
    }`}
  >
    <div className="p-3.5 border-b border-[#E2E8F0] flex items-center justify-between">
      {!collapsed && (
        <div className="flex items-center gap-2.5 overflow-hidden">
          <div className="w-8 h-8 rounded-lg bg-[#2563EB] flex items-center justify-center text-white shrink-0 font-bold text-sm">
            ✒️
          </div>
          <div className="truncate">
            <div className="text-sm font-bold text-[#0F172A] tracking-tight">ResearchAI</div>
            <div className="text-[10px] text-[#64748B] font-medium truncate">Autonomous Research Agent</div>
          </div>
        </div>
      )}
      <button
        onClick={onToggleCollapse}
        title={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}
        aria-label={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}
        className="p-1 rounded-lg text-[#64748B] hover:text-[#0F172A] hover:bg-[#F1F5F9] mx-auto transition-colors"
      >
        {collapsed ? <ChevronRight className="w-4 h-4" /> : <ChevronLeft className="w-4 h-4" />}
      </button>
    </div>

    <nav aria-label="Main navigation" className="flex-1 py-3 px-2 space-y-1 overflow-y-auto">
      {navItems.map((item) => {
        const Icon = item.icon;
        const isActive = currentView === item.id ||
          (item.id === 'dashboard' && currentView === 'landing');
        return (
          <button
            key={item.id}
            onClick={() => onNavigate(item.id)}
            title={collapsed ? item.label : undefined}
            aria-current={isActive ? 'page' : undefined}
            className={`w-full flex items-center gap-3 px-2.5 py-2.5 rounded-lg text-xs font-medium transition-all group ${
              isActive
                ? 'bg-[#EFF6FF] text-[#2563EB] font-semibold'
                : 'text-[#475569] hover:text-[#0F172A] hover:bg-[#F8FAFC]'
            }`}
          >
            <Icon className={`w-4 h-4 shrink-0 ${
              isActive ? 'text-[#2563EB]' : 'text-[#64748B] group-hover:text-[#0F172A]'
            }`} />
            {!collapsed && <span className="flex-1 text-left truncate">{item.label}</span>}
          </button>
        );
      })}
    </nav>
  </aside>
);

export default Sidebar;
