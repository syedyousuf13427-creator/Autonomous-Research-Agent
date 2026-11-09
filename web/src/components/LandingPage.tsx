import React, { useState } from 'react';
import {
  FileText,
  Bookmark,
  Sparkles,
  ArrowRight,
  TrendingUp,
  Search,
  MessageSquare,
  ListChecks,
  SlidersHorizontal,
  PenLine,
  FolderOpen,
  ChevronRight,
  MoreVertical,
} from 'lucide-react';

interface LandingPageProps {
  onNavigate: (view: string) => void;
  onStartResearch: (query: string) => void;
}

export const LandingPage: React.FC<LandingPageProps> = ({
  onNavigate,
  onStartResearch,
}) => {
  const [query, setQuery] = useState('');
  const [researchMode, setResearchMode] = useState('Deep Research');

  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (query.trim()) {
      onStartResearch(query.trim());
    }
  };

  return (
    <div className="space-y-6 max-w-7xl mx-auto pb-12">
      
      {/* ── 1. WELCOME HERO BANNER ────────────────────────────────────────── */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 pt-2">
        <div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-[#0F172A] tracking-tight">
            Welcome back, Syed!
          </h1>
          <p className="text-xs sm:text-sm text-[#64748B] mt-1 font-normal">
            Your AI research assistant for academic discovery and writing.
          </p>
        </div>
        <div className="text-xs font-medium text-[#64748B]">
          Sunday, 19 October 2025
        </div>
      </div>

      {/* ── 2. TOP 4 METRIC STAT CARDS ────────────────────────────────────── */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {/* Card 1: Papers Saved */}
        <div className="bg-white rounded-2xl p-4 border border-[#E2E8F0] shadow-xs flex items-center gap-3.5 hover:shadow-sm transition-shadow">
          <div className="w-11 h-11 rounded-xl bg-[#EFF6FF] text-[#2563EB] flex items-center justify-center text-lg shrink-0">
            📄
          </div>
          <div>
            <div className="text-2xl font-bold text-[#0F172A] leading-tight">24</div>
            <div className="text-xs text-[#475569] font-medium">Papers Saved</div>
            <div className="text-[11px] text-emerald-600 font-semibold flex items-center gap-1 mt-0.5">
              <span>↑ +6 this week</span>
            </div>
          </div>
        </div>

        {/* Card 2: Research Reports */}
        <div className="bg-white rounded-2xl p-4 border border-[#E2E8F0] shadow-xs flex items-center gap-3.5 hover:shadow-sm transition-shadow">
          <div className="w-11 h-11 rounded-xl bg-[#ECFEFF] text-[#06B6D4] flex items-center justify-center text-lg shrink-0">
            📋
          </div>
          <div>
            <div className="text-2xl font-bold text-[#0F172A] leading-tight">8</div>
            <div className="text-xs text-[#475569] font-medium">Research Reports</div>
            <div className="text-[11px] text-emerald-600 font-semibold flex items-center gap-1 mt-0.5">
              <span>↑ +3 this week</span>
            </div>
          </div>
        </div>

        {/* Card 3: Active Projects */}
        <div className="bg-white rounded-2xl p-4 border border-[#E2E8F0] shadow-xs flex items-center gap-3.5 hover:shadow-sm transition-shadow">
          <div className="w-11 h-11 rounded-xl bg-[#F5F3FF] text-[#8B5CF6] flex items-center justify-center text-lg shrink-0">
            📁
          </div>
          <div>
            <div className="text-2xl font-bold text-[#0F172A] leading-tight">5</div>
            <div className="text-xs text-[#475569] font-medium">Active Projects</div>
            <div className="text-[11px] text-emerald-600 font-semibold flex items-center gap-1 mt-0.5">
              <span>↑ +2 this week</span>
            </div>
          </div>
        </div>

        {/* Card 4: Searches This Month */}
        <div className="bg-white rounded-2xl p-4 border border-[#E2E8F0] shadow-xs flex items-center gap-3.5 hover:shadow-sm transition-shadow">
          <div className="w-11 h-11 rounded-xl bg-[#FFFBEB] text-[#F59E0B] flex items-center justify-center text-lg shrink-0">
            📊
          </div>
          <div>
            <div className="text-2xl font-bold text-[#0F172A] leading-tight">42</div>
            <div className="text-xs text-[#475569] font-medium">Searches This Month</div>
            <div className="text-[11px] text-emerald-600 font-semibold flex items-center gap-1 mt-0.5">
              <span>↑ +18% from last month</span>
            </div>
          </div>
        </div>
      </div>

      {/* ── 3. QUERY COMPOSER SECTION ("What would you like to research today?") ── */}
      <div className="bg-white rounded-2xl p-4 sm:p-5 border border-[#E2E8F0] shadow-xs space-y-3">
        <h2 className="text-sm sm:text-base font-bold text-[#0F172A]">
          What would you like to research today?
        </h2>

        <form onSubmit={handleSearchSubmit} className="flex flex-col sm:flex-row items-center gap-2">
          <div className="flex-1 w-full bg-[#F8FAFC] border border-[#E2E8F0] rounded-xl px-3.5 py-2.5 flex items-center gap-2 focus-within:border-[#2563EB] focus-within:bg-white focus-within:ring-2 focus-within:ring-[#2563EB]/15 transition-all">
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Ask a research question or search for papers..."
              className="w-full bg-transparent text-xs sm:text-sm text-[#0F172A] placeholder-[#94A3B8] focus:outline-none"
            />
          </div>

          <div className="flex items-center gap-2 w-full sm:w-auto">
            <select
              value={researchMode}
              onChange={(e) => setResearchMode(e.target.value)}
              className="px-3 py-2.5 text-xs font-semibold rounded-xl border border-[#E2E8F0] bg-[#F8FAFC] text-[#0F172A] focus:outline-none focus:border-[#2563EB]"
            >
              <option value="Deep Research">Deep Research ⌄</option>
              <option value="Literature Search">Literature Search</option>
              <option value="Summarize">Summarize</option>
              <option value="Compare">Compare</option>
            </select>

            <button
              type="submit"
              className="w-10 h-10 rounded-xl bg-[#2563EB] hover:bg-[#1D4ED8] text-white flex items-center justify-center shrink-0 shadow-sm shadow-[#2563EB]/30 transition-transform active:scale-95"
            >
              <ArrowRight className="w-4 h-4" />
            </button>
          </div>
        </form>

        {/* Action Pills Row */}
        <div className="flex flex-wrap items-center gap-2 pt-1">
          <button
            onClick={() => onNavigate('deep-research')}
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-[#2563EB] bg-[#EFF6FF] text-[#2563EB] text-xs font-semibold"
          >
            <span>📄</span>
            <span>Research</span>
          </button>
          <button
            onClick={() => onNavigate('summarizer')}
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-[#E2E8F0] hover:border-[#2563EB] text-[#475569] text-xs font-medium transition-colors"
          >
            <span>📑</span>
            <span>Summarize</span>
          </button>
          <button
            onClick={() => onNavigate('comparison')}
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-[#E2E8F0] hover:border-[#2563EB] text-[#475569] text-xs font-medium transition-colors"
          >
            <span>📊</span>
            <span>Compare</span>
          </button>
          <button
            onClick={() => onNavigate('writer')}
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-[#E2E8F0] hover:border-[#2563EB] text-[#475569] text-xs font-medium transition-colors"
          >
            <span>✏️</span>
            <span>Write</span>
          </button>
          <button
            onClick={() => onNavigate('pdf')}
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-[#E2E8F0] hover:border-[#2563EB] text-[#475569] text-xs font-medium transition-colors"
          >
            <span>📄</span>
            <span>Analyze PDF</span>
          </button>
          <button
            onClick={() => onNavigate('literature-review')}
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-[#E2E8F0] hover:border-[#2563EB] text-[#475569] text-xs font-medium transition-colors"
          >
            <span>📚</span>
            <span>Literature Review</span>
          </button>
        </div>
      </div>

      {/* ── 4. MIDDLE 3-COLUMN SECTION (Recent Papers, Reports, Quick Actions) ── */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
        
        {/* Column 1: Recent Papers */}
        <div className="bg-white rounded-2xl p-4 sm:p-5 border border-[#E2E8F0] shadow-xs flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between mb-3 pb-2 border-b border-[#F1F5F9]">
              <h3 className="text-sm font-bold text-[#0F172A]">Recent Papers</h3>
              <button
                onClick={() => onNavigate('library')}
                className="text-xs font-semibold text-[#2563EB] hover:underline"
              >
                View all →
              </button>
            </div>

            <div className="space-y-3">
              <div className="flex items-center justify-between gap-2 p-1.5 rounded-lg hover:bg-[#F8FAFC]">
                <div className="flex items-center gap-2.5 overflow-hidden">
                  <div className="w-7 h-9 rounded bg-[#F1F5F9] border border-[#E2E8F0] flex items-center justify-center text-[10px] text-[#64748B] shrink-0">
                    📄
                  </div>
                  <div className="truncate">
                    <div className="text-xs font-semibold text-[#0F172A] truncate">
                      A Survey of Large Language Models
                    </div>
                    <div className="text-[11px] text-[#64748B]">OpenAI · 2024 · arXiv:2401.12345</div>
                  </div>
                </div>
                <div className="flex items-center gap-1.5 shrink-0">
                  <span className="text-[10px] font-semibold px-1.5 py-0.5 rounded bg-[#EFF6FF] text-[#2563EB] border border-[#BFDBFE]">PDF</span>
                  <MoreVertical className="w-3.5 h-3.5 text-[#94A3B8]" />
                </div>
              </div>

              <div className="flex items-center justify-between gap-2 p-1.5 rounded-lg hover:bg-[#F8FAFC]">
                <div className="flex items-center gap-2.5 overflow-hidden">
                  <div className="w-7 h-9 rounded bg-[#F1F5F9] border border-[#E2E8F0] flex items-center justify-center text-[10px] text-[#64748B] shrink-0">
                    📄
                  </div>
                  <div className="truncate">
                    <div className="text-xs font-semibold text-[#0F172A] truncate">
                      Transformer Architecture in NLP
                    </div>
                    <div className="text-[11px] text-[#64748B]">Vaswani et al. · 2017 · NeurIPS</div>
                  </div>
                </div>
                <div className="flex items-center gap-1.5 shrink-0">
                  <span className="text-[10px] font-semibold px-1.5 py-0.5 rounded bg-[#EFF6FF] text-[#2563EB] border border-[#BFDBFE]">PDF</span>
                  <MoreVertical className="w-3.5 h-3.5 text-[#94A3B8]" />
                </div>
              </div>

              <div className="flex items-center justify-between gap-2 p-1.5 rounded-lg hover:bg-[#F8FAFC]">
                <div className="flex items-center gap-2.5 overflow-hidden">
                  <div className="w-7 h-9 rounded bg-[#F1F5F9] border border-[#E2E8F0] flex items-center justify-center text-[10px] text-[#64748B] shrink-0">
                    📄
                  </div>
                  <div className="truncate">
                    <div className="text-xs font-semibold text-[#0F172A] truncate">
                      Recent Advances in Computer Vision
                    </div>
                    <div className="text-[11px] text-[#64748B]">IEEE · 2024 · TPAMI</div>
                  </div>
                </div>
                <div className="flex items-center gap-1.5 shrink-0">
                  <span className="text-[10px] font-semibold px-1.5 py-0.5 rounded bg-[#EFF6FF] text-[#2563EB] border border-[#BFDBFE]">PDF</span>
                  <MoreVertical className="w-3.5 h-3.5 text-[#94A3B8]" />
                </div>
              </div>

              <div className="flex items-center justify-between gap-2 p-1.5 rounded-lg hover:bg-[#F8FAFC]">
                <div className="flex items-center gap-2.5 overflow-hidden">
                  <div className="w-7 h-9 rounded bg-[#F1F5F9] border border-[#E2E8F0] flex items-center justify-center text-[10px] text-[#64748B] shrink-0">
                    📄
                  </div>
                  <div className="truncate">
                    <div className="text-xs font-semibold text-[#0F172A] truncate">
                      Graph Neural Networks for Research
                    </div>
                    <div className="text-[11px] text-[#64748B]">Zhou et al. · 2023 · Nature Mach. Intel.</div>
                  </div>
                </div>
                <div className="flex items-center gap-1.5 shrink-0">
                  <span className="text-[10px] font-semibold px-1.5 py-0.5 rounded bg-[#EFF6FF] text-[#2563EB] border border-[#BFDBFE]">PDF</span>
                  <MoreVertical className="w-3.5 h-3.5 text-[#94A3B8]" />
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Column 2: Recent Research Reports */}
        <div className="bg-white rounded-2xl p-4 sm:p-5 border border-[#E2E8F0] shadow-xs flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between mb-3 pb-2 border-b border-[#F1F5F9]">
              <h3 className="text-sm font-bold text-[#0F172A]">Recent Research Reports</h3>
              <button
                onClick={() => onNavigate('deep-research')}
                className="text-xs font-semibold text-[#2563EB] hover:underline"
              >
                View all →
              </button>
            </div>

            <div className="space-y-3">
              <div className="flex items-center justify-between gap-2 p-1.5 rounded-lg hover:bg-[#F8FAFC] cursor-pointer">
                <div className="flex items-center gap-2.5">
                  <div className="w-8 h-8 rounded-lg bg-[#EFF6FF] text-[#2563EB] flex items-center justify-center text-sm shrink-0">
                    📄
                  </div>
                  <div>
                    <div className="text-xs font-semibold text-[#0F172A]">Impact of AI in Education</div>
                    <div className="text-[11px] text-[#64748B]">Literature Review · 12 sources · 2 days ago</div>
                  </div>
                </div>
                <ChevronRight className="w-4 h-4 text-[#94A3B8]" />
              </div>

              <div className="flex items-center justify-between gap-2 p-1.5 rounded-lg hover:bg-[#F8FAFC] cursor-pointer">
                <div className="flex items-center gap-2.5">
                  <div className="w-8 h-8 rounded-lg bg-[#ECFEFF] text-[#06B6D4] flex items-center justify-center text-sm shrink-0">
                    🌿
                  </div>
                  <div>
                    <div className="text-xs font-semibold text-[#0F172A]">Climate Change and Renewable Energy</div>
                    <div className="text-[11px] text-[#64748B]">Deep Research · 18 sources · 5 days ago</div>
                  </div>
                </div>
                <ChevronRight className="w-4 h-4 text-[#94A3B8]" />
              </div>

              <div className="flex items-center justify-between gap-2 p-1.5 rounded-lg hover:bg-[#F8FAFC] cursor-pointer">
                <div className="flex items-center gap-2.5">
                  <div className="w-8 h-8 rounded-lg bg-[#F5F3FF] text-[#8B5CF6] flex items-center justify-center text-sm shrink-0">
                    🤖
                  </div>
                  <div>
                    <div className="text-xs font-semibold text-[#0F172A]">Transformer Models Analysis</div>
                    <div className="text-[11px] text-[#64748B]">Comparative Study · 15 sources · 1 week ago</div>
                  </div>
                </div>
                <ChevronRight className="w-4 h-4 text-[#94A3B8]" />
              </div>

              <div className="flex items-center justify-between gap-2 p-1.5 rounded-lg hover:bg-[#F8FAFC] cursor-pointer">
                <div className="flex items-center gap-2.5">
                  <div className="w-8 h-8 rounded-lg bg-[#FFFBEB] text-[#F59E0B] flex items-center justify-center text-sm shrink-0">
                    💊
                  </div>
                  <div>
                    <div className="text-xs font-semibold text-[#0F172A]">Healthcare AI Applications</div>
                    <div className="text-[11px] text-[#64748B]">Research Report · 10 sources · 1 week ago</div>
                  </div>
                </div>
                <ChevronRight className="w-4 h-4 text-[#94A3B8]" />
              </div>
            </div>
          </div>
        </div>

        {/* Column 3: Quick Actions */}
        <div className="bg-white rounded-2xl p-4 sm:p-5 border border-[#E2E8F0] shadow-xs flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between mb-3 pb-2 border-b border-[#F1F5F9]">
              <h3 className="text-sm font-bold text-[#0F172A]">Quick Actions</h3>
            </div>

            <div className="space-y-2">
              <button
                onClick={() => onNavigate('ai-search')}
                className="w-full flex items-center justify-between p-2 rounded-xl hover:bg-[#F8FAFC] text-left transition-colors group"
              >
                <div className="flex items-center gap-3">
                  <div className="w-8 h-8 rounded-lg bg-[#EFF6FF] text-[#2563EB] flex items-center justify-center text-sm shrink-0">
                    🔍
                  </div>
                  <div>
                    <div className="text-xs font-semibold text-[#0F172A] group-hover:text-[#2563EB]">Search Academic Papers</div>
                    <div className="text-[11px] text-[#64748B]">Find and explore papers</div>
                  </div>
                </div>
                <ChevronRight className="w-4 h-4 text-[#94A3B8]" />
              </button>

              <button
                onClick={() => onNavigate('pdf')}
                className="w-full flex items-center justify-between p-2 rounded-xl hover:bg-[#F8FAFC] text-left transition-colors group"
              >
                <div className="flex items-center gap-3">
                  <div className="w-8 h-8 rounded-lg bg-[#F5F3FF] text-[#8B5CF6] flex items-center justify-center text-sm shrink-0">
                    💬
                  </div>
                  <div>
                    <div className="text-xs font-semibold text-[#0F172A] group-hover:text-[#2563EB]">Chat with PDF</div>
                    <div className="text-[11px] text-[#64748B]">Upload and analyze papers</div>
                  </div>
                </div>
                <ChevronRight className="w-4 h-4 text-[#94A3B8]" />
              </button>

              <button
                onClick={() => onNavigate('literature-review')}
                className="w-full flex items-center justify-between p-2 rounded-xl hover:bg-[#F8FAFC] text-left transition-colors group"
              >
                <div className="flex items-center gap-3">
                  <div className="w-8 h-8 rounded-lg bg-[#ECFDF5] text-[#10B981] flex items-center justify-center text-sm shrink-0">
                    📋
                  </div>
                  <div>
                    <div className="text-xs font-semibold text-[#0F172A] group-hover:text-[#2563EB]">Generate Literature Review</div>
                    <div className="text-[11px] text-[#64748B]">Create structured review</div>
                  </div>
                </div>
                <ChevronRight className="w-4 h-4 text-[#94A3B8]" />
              </button>

              <button
                onClick={() => onNavigate('comparison')}
                className="w-full flex items-center justify-between p-2 rounded-xl hover:bg-[#F8FAFC] text-left transition-colors group"
              >
                <div className="flex items-center gap-3">
                  <div className="w-8 h-8 rounded-lg bg-[#FFFBEB] text-[#F59E0B] flex items-center justify-center text-sm shrink-0">
                    📊
                  </div>
                  <div>
                    <div className="text-xs font-semibold text-[#0F172A] group-hover:text-[#2563EB]">Compare Papers</div>
                    <div className="text-[11px] text-[#64748B]">Analyze multiple papers</div>
                  </div>
                </div>
                <ChevronRight className="w-4 h-4 text-[#94A3B8]" />
              </button>

              <button
                onClick={() => onNavigate('writer')}
                className="w-full flex items-center justify-between p-2 rounded-xl hover:bg-[#F8FAFC] text-left transition-colors group"
              >
                <div className="flex items-center gap-3">
                  <div className="w-8 h-8 rounded-lg bg-[#FDF2F8] text-[#EC4899] flex items-center justify-center text-sm shrink-0">
                    ✏️
                  </div>
                  <div>
                    <div className="text-xs font-semibold text-[#0F172A] group-hover:text-[#2563EB]">AI Writing Studio</div>
                    <div className="text-[11px] text-[#64748B]">Write and cite with AI</div>
                  </div>
                </div>
                <ChevronRight className="w-4 h-4 text-[#94A3B8]" />
              </button>
            </div>
          </div>
        </div>

      </div>

      {/* ── 5. BOTTOM 3-COLUMN SECTION (Research Activity, Topics, Recent Projects) ── */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
        
        {/* Column 1: Research Activity */}
        <div className="bg-white rounded-2xl p-4 sm:p-5 border border-[#E2E8F0] shadow-xs">
          <div className="flex items-center justify-between mb-2">
            <h3 className="text-sm font-bold text-[#0F172A]">Research Activity</h3>
            <span className="text-xs text-[#64748B] font-medium">Last 30 days ▾</span>
          </div>
          <div className="flex items-center gap-4 text-[11px] text-[#64748B] mb-3">
            <span className="flex items-center gap-1.5">
              <span className="w-2 h-2 rounded-full bg-[#3B82F6]" />
              Searches
            </span>
            <span className="flex items-center gap-1.5">
              <span className="w-2 h-2 rounded-full bg-[#06B6D4]" />
              Papers Saved
            </span>
          </div>

          {/* Bar Chart Visualization */}
          <div className="h-36 flex items-end justify-between gap-2 pt-4 px-1 border-b border-[#F1F5F9]">
            {[
              { label: 'Sep 20', s: 40, p: 25 },
              { label: 'Sep 27', s: 65, p: 35 },
              { label: 'Oct 4', s: 50, p: 30 },
              { label: 'Oct 11', s: 80, p: 55 },
              { label: 'Oct 18', s: 95, p: 70 },
            ].map((bar, i) => (
              <div key={i} className="flex-1 flex flex-col items-center gap-1.5 h-full justify-end">
                <div className="w-full flex items-end justify-center gap-1 h-28">
                  <div
                    style={{ height: `${bar.s}%` }}
                    className="w-2 sm:w-2.5 bg-[#3B82F6] rounded-t-sm transition-all"
                  />
                  <div
                    style={{ height: `${bar.p}%` }}
                    className="w-2 sm:w-2.5 bg-[#06B6D4] rounded-t-sm transition-all"
                  />
                </div>
                <span className="text-[10px] text-[#94A3B8]">{bar.label}</span>
              </div>
            ))}
          </div>
        </div>

        {/* Column 2: Research Topics */}
        <div className="bg-white rounded-2xl p-4 sm:p-5 border border-[#E2E8F0] shadow-xs">
          <div className="flex items-center justify-between mb-3 pb-2 border-b border-[#F1F5F9]">
            <h3 className="text-sm font-bold text-[#0F172A]">Research Topics</h3>
            <span className="text-xs font-semibold text-[#2563EB] hover:underline cursor-pointer">
              View all →
            </span>
          </div>

          <div className="space-y-2 text-xs">
            <div className="flex items-center justify-between py-1">
              <span className="flex items-center gap-2 text-[#0F172A]">
                <span className="w-2 h-2 rounded-full bg-[#3B82F6]" />
                Artificial Intelligence
              </span>
              <span className="px-2 py-0.5 rounded-full bg-[#F1F5F9] text-[#475569] font-semibold text-[11px]">18</span>
            </div>
            <div className="flex items-center justify-between py-1">
              <span className="flex items-center gap-2 text-[#0F172A]">
                <span className="w-2 h-2 rounded-full bg-[#EF4444]" />
                Computer Vision
              </span>
              <span className="px-2 py-0.5 rounded-full bg-[#F1F5F9] text-[#475569] font-semibold text-[11px]">12</span>
            </div>
            <div className="flex items-center justify-between py-1">
              <span className="flex items-center gap-2 text-[#0F172A]">
                <span className="w-2 h-2 rounded-full bg-[#F59E0B]" />
                Natural Language Processing
              </span>
              <span className="px-2 py-0.5 rounded-full bg-[#F1F5F9] text-[#475569] font-semibold text-[11px]">10</span>
            </div>
            <div className="flex items-center justify-between py-1">
              <span className="flex items-center gap-2 text-[#0F172A]">
                <span className="w-2 h-2 rounded-full bg-[#10B981]" />
                Renewable Energy
              </span>
              <span className="px-2 py-0.5 rounded-full bg-[#F1F5F9] text-[#475569] font-semibold text-[11px]">8</span>
            </div>
            <div className="flex items-center justify-between py-1">
              <span className="flex items-center gap-2 text-[#0F172A]">
                <span className="w-2 h-2 rounded-full bg-[#8B5CF6]" />
                Climate Change
              </span>
              <span className="px-2 py-0.5 rounded-full bg-[#F1F5F9] text-[#475569] font-semibold text-[11px]">6</span>
            </div>
            <div className="flex items-center justify-between py-1">
              <span className="flex items-center gap-2 text-[#0F172A]">
                <span className="w-2 h-2 rounded-full bg-[#EC4899]" />
                Healthcare AI
              </span>
              <span className="px-2 py-0.5 rounded-full bg-[#F1F5F9] text-[#475569] font-semibold text-[11px]">5</span>
            </div>
          </div>
        </div>

        {/* Column 3: Recent Projects */}
        <div className="bg-white rounded-2xl p-4 sm:p-5 border border-[#E2E8F0] shadow-xs">
          <div className="flex items-center justify-between mb-3 pb-2 border-b border-[#F1F5F9]">
            <h3 className="text-sm font-bold text-[#0F172A]">Recent Projects</h3>
            <span className="text-xs font-semibold text-[#2563EB] hover:underline cursor-pointer">
              View all →
            </span>
          </div>

          <div className="space-y-3">
            <div className="flex items-center gap-3 p-1 rounded-lg hover:bg-[#F8FAFC]">
              <span className="text-xl">📁</span>
              <div>
                <div className="text-xs font-semibold text-[#0F172A]">Autonomous Driving Research</div>
                <div className="text-[11px] text-[#64748B]">12 papers · Updated 3 days ago</div>
              </div>
            </div>

            <div className="flex items-center gap-3 p-1 rounded-lg hover:bg-[#F8FAFC]">
              <span className="text-xl">📁</span>
              <div>
                <div className="text-xs font-semibold text-[#0F172A]">Climate Change Study</div>
                <div className="text-[11px] text-[#64748B]">8 papers · Updated 1 week ago</div>
              </div>
            </div>

            <div className="flex items-center gap-3 p-1 rounded-lg hover:bg-[#F8FAFC]">
              <span className="text-xl">📁</span>
              <div>
                <div className="text-xs font-semibold text-[#0F172A]">NLP Research</div>
                <div className="text-[11px] text-[#64748B]">15 papers · Updated 1 week ago</div>
              </div>
            </div>

            <div className="flex items-center gap-3 p-1 rounded-lg hover:bg-[#F8FAFC]">
              <span className="text-xl">📁</span>
              <div>
                <div className="text-xs font-semibold text-[#0F172A]">Healthcare AI</div>
                <div className="text-[11px] text-[#64748B]">10 papers · Updated 2 weeks ago</div>
              </div>
            </div>
          </div>
        </div>

      </div>

    </div>
  );
};
