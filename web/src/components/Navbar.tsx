import React from 'react';
import { LogOut, UserCircle2 } from 'lucide-react';
import type { AuthUser } from '../api';
interface NavbarProps { mockMode:boolean; onToggleMock:()=>void; backendOnline:boolean; user:AuthUser; onLogout:()=>void; }
export const Navbar: React.FC<NavbarProps> = ({mockMode,onToggleMock,backendOnline,user,onLogout}) => (
<header className="sticky top-0 z-40 bg-white border-b border-[#E2E8F0] px-4 sm:px-6 h-14 flex items-center justify-between gap-4">
  <div className="text-sm font-semibold text-[#0F172A]">Research Workspace</div>
  <div className="flex items-center gap-3">
    <button onClick={onToggleMock} aria-label={`Switch to ${mockMode?'live':'mock'} execution mode`} className="text-xs px-2.5 py-1.5 rounded-lg border border-[#E2E8F0] bg-white hover:bg-[#F8FAFC] text-[#475569] font-medium flex items-center gap-1.5">
      <span className={`w-2 h-2 rounded-full ${mockMode?'bg-amber-500':'bg-emerald-500'}`}/><span>{mockMode?'Mock mode':'Live mode'}</span>
    </button>
    <div className="hidden sm:flex items-center gap-1.5 text-xs text-[#64748B]" title={user.email}><UserCircle2 className="w-4 h-4"/><span>{user.full_name}</span></div>
    <div className="hidden md:flex items-center gap-1.5 text-xs text-[#64748B] px-2 py-1 rounded-lg bg-[#F8FAFC]"><span className={`w-2 h-2 rounded-full ${backendOnline?'bg-emerald-500':'bg-rose-500'}`}/>{backendOnline?'API connected':'API offline'}</div>
    <button onClick={onLogout} className="inline-flex items-center gap-1.5 text-xs font-medium text-[#475569] hover:text-[#0F172A] px-2 py-1.5 rounded-lg hover:bg-[#F1F5F9]"><LogOut className="w-4 h-4"/><span className="hidden sm:inline">Sign out</span></button>
  </div>
</header>);
export default Navbar;
