import React from 'react';
import {
  Brain,
  LayoutDashboard,
  Database,
  BarChart3,
  Cpu,
  FileText,
  Sparkles,
  PlusCircle,
  Zap,
  Activity,
  Bot
} from 'lucide-react';
import { usePipeline } from '../context/PipelineContext';

export const Navbar = () => {
  const { currentTab, setCurrentTab, runResult, profile, handleReset, systemStatus } = usePipeline();

  const isAgentic = runResult?.run_mode === 'agentic';

  const navItems = [
    { id: 'overview', label: 'Overview', icon: LayoutDashboard, disabled: !runResult },
    { id: 'dataset', label: 'Dataset', icon: Database, disabled: !profile && !runResult },
    { id: 'explore', label: 'Explore', icon: BarChart3, disabled: !runResult },
    { id: 'models', label: 'Models', icon: Cpu, disabled: !runResult },
    { id: 'activity', label: 'Agent Activity', icon: Activity, disabled: !runResult, highlight: isAgentic },
    { id: 'report', label: 'Report', icon: FileText, disabled: !runResult },
    { id: 'predict', label: 'Predict', icon: Sparkles, disabled: !runResult }
  ];

  const problemType = runResult?.analysis?.problem_type || profile?.detected_problem_type;
  const filename = runResult?.dataset?.filename || profile?.filename;
  const runMode = runResult?.run_mode || 'fast';
  const agentReady = systemStatus?.llm?.agentic_ready;

  return (
    <header className="sticky top-0 z-50 glass-panel border-b border-slate-800/80">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-14">
          {/* Brand */}
          <div
            className="flex items-center gap-2.5 cursor-pointer"
            onClick={() => setCurrentTab(runResult ? 'overview' : 'upload')}
          >
            <div className="w-8 h-8 rounded-lg bg-gradient-to-tr from-brand-600 to-sky-400 p-0.5 shadow-md shadow-brand-500/20 flex items-center justify-center">
              <Brain className="w-4.5 h-4.5 text-white" />
            </div>
            <div className="flex items-center gap-2">
              <span className="font-bold text-sm tracking-tight text-white">AutoDataScience</span>
              {runResult && (
                <span
                  className={`text-[9px] uppercase font-mono px-2 py-0.5 rounded font-bold border ${
                    runMode === 'agentic'
                      ? 'bg-indigo-500/15 text-indigo-300 border-indigo-500/30'
                      : 'bg-brand-500/15 text-brand-300 border-brand-500/30'
                  }`}
                >
                  {runMode === 'agentic' ? '✦ Agentic' : '⚡ Fast'}
                </span>
              )}
            </div>
          </div>

          {/* Navigation Links */}
          <nav className="hidden md:flex items-center gap-1 bg-slate-900/60 p-1 rounded-xl border border-slate-800/80">
            {navItems.map((item) => {
              const Icon = item.icon;
              const isActive = currentTab === item.id;
              const isDisabled = item.disabled;

              return (
                <button
                  key={item.id}
                  disabled={isDisabled}
                  onClick={() => setCurrentTab(item.id)}
                  className={`flex items-center gap-1.5 px-3 py-1 rounded-lg text-xs font-medium transition-all ${
                    isActive
                      ? 'bg-brand-600 text-white shadow-sm shadow-brand-600/30'
                      : isDisabled
                      ? 'text-slate-600 cursor-not-allowed opacity-40'
                      : 'text-slate-400 hover:text-white hover:bg-slate-800'
                  }`}
                >
                  <Icon className={`w-3.5 h-3.5 ${item.highlight && !isActive ? 'text-indigo-400' : ''}`} />
                  <span>{item.label}</span>
                </button>
              );
            })}
          </nav>

          {/* Right Actions & Status */}
          <div className="flex items-center gap-2.5">
            {/* Active Dataset Pill */}
            {filename && (
              <div className="hidden lg:flex items-center gap-2 px-2.5 py-1 rounded-lg bg-slate-900/80 border border-slate-800 text-xs">
                <div className="w-1.5 h-1.5 rounded-full bg-emerald-400" />
                <span className="text-slate-300 font-mono truncate max-w-[120px]">{filename}</span>
                {problemType && (
                  <span className="text-[9px] uppercase font-semibold text-slate-400 bg-slate-800 px-1.5 py-0.5 rounded">
                    {problemType}
                  </span>
                )}
              </div>
            )}

            {/* Model Readiness Pill */}
            <div
              className={`flex items-center gap-1.5 px-2.5 py-1 rounded-lg border text-[11px] font-mono ${
                agentReady
                  ? 'bg-indigo-500/10 border-indigo-500/20 text-indigo-300'
                  : 'bg-slate-900/80 border-slate-800 text-slate-400'
              }`}
              title={agentReady ? 'Agentic Reasoning Ready (llama3.1:8b)' : 'Agentic mode requires llama3.1:8b installed in Ollama'}
            >
              <Bot className={`w-3.5 h-3.5 ${agentReady ? 'text-indigo-400' : 'text-slate-500'}`} />
              <span className="hidden sm:inline">{agentReady ? 'llama3.1:8b' : 'Fast Mode'}</span>
            </div>

            {/* New Dataset Button */}
            {(profile || runResult) && (
              <button
                onClick={handleReset}
                className="flex items-center gap-1 px-2.5 py-1 rounded-lg bg-slate-800 hover:bg-slate-700 text-xs text-slate-200 border border-slate-700 transition-colors"
              >
                <PlusCircle className="w-3 h-3 text-brand-400" />
                <span>New</span>
              </button>
            )}
          </div>
        </div>
      </div>
    </header>
  );
};
